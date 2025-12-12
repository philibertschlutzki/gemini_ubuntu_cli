"""
src/core/objective_runner.py

The heart of the system - orchestrates the entire objective execution.
"""

import asyncio
import json
import time
import re
import os
from datetime import datetime
from typing import Optional, Dict, Any, List
from enum import Enum
import logging
from types import SimpleNamespace

from src.core.context_manager import ContextManager
from src.execution.action_executor import ActionExecutor
from src.execution.criteria_evaluator import CriteriaEvaluator
from src.core.state_assessor import StateAssessor
from src.reporting.markdown_reporter import MarkdownReporter
from src.reporting.error_logger import ErrorLogger
from src.reporting.github_publisher import GitHubPublisher
from src.ai.gemini_async import GeminiClient
from src.learning.learnings_store import LearningsStore
from src.learning.pattern_extractor import PatternExtractor
from src.shared.models import ExecutionStatus, ObjectiveSpec, ExecutionStateEnum, ExecutionResult, ActionPlan
from src.shared.logger import setup_logging
try:
    from src.shared.config import settings
except ImportError:
    settings = None

logger = setup_logging(__name__)

class IterationResult(Enum):
    CONTINUE = "CONTINUE"
    SUCCESS = "SUCCESS"
    MAX_ITERATIONS_REACHED = "MAX_ITERATIONS_REACHED"
    API_ERROR = "API_ERROR"
    COMMAND_ERROR = "COMMAND_ERROR"
    UNEXPECTED_ERROR = "UNEXPECTED_ERROR"

class ObjectiveRunner:
    """
    Main execution orchestrator.
    """

    def __init__(
        self,
        objective_spec: ObjectiveSpec,
        config: Dict[str, Any],
        run_id: str
    ):
        self.objective = objective_spec
        self.config = config
        self.run_id = run_id

        # State tracking
        self.iteration = 0
        self.max_iterations = objective_spec.configuration.max_iterations
        self.stop_on_first_error = objective_spec.configuration.pause_after_error
        self.success_criteria_met = False
        self.start_time = time.time()
        self.execution_errors = [] # Initialized here as requested
        self.execution_history: List[ExecutionResult] = []
        self.retry_count = 0
        self.last_github_push_time = 0

        # Initialize components
        # Restore fallback to settings.GEMINI_API_KEY
        api_key = config.get('GEMINI_API_KEY')
        if not api_key and settings:
            api_key = settings.GEMINI_API_KEY

        self.gemini_client = GeminiClient(api_key=api_key)
        self.context_manager = ContextManager()
        self.learnings_store = LearningsStore()
        self.state_assessor = StateAssessor()
        self.action_executor = ActionExecutor(timeout_seconds=objective_spec.configuration.command_timeout)
        self.criteria_evaluator = CriteriaEvaluator(self.gemini_client, action_executor=self.action_executor)
        self.reporter = MarkdownReporter(config.get('runs_dir', 'runs'), run_id)
        # Set objective for reporter
        self.reporter.set_objective(self.objective)

        self.error_logger = ErrorLogger(config.get('runs_dir', 'runs'), run_id)

        # GitHub Publisher
        self.github_publisher = GitHubPublisher(
            repo_path=config.get('repo_path', '.'),
            github_token=config.get('GITHUB_TOKEN', os.environ.get('GITHUB_TOKEN', '')),
            branch=config.get('github_branch', 'main')
        )

        # Status tracking
        self.current_status = ExecutionStatus(
            objective_id=objective_spec.id or run_id,
            start_time=datetime.now(),
            current_iteration=0,
            status=ExecutionStateEnum.PENDING,
            progress=0.0
        )

        # Pause/Resume control
        self.paused = False

    async def run(self) -> Dict[str, Any]:
        """
        Main execution method.
        """
        logger.info(f"Starting objective: {self.objective.title}")

        try:
            # Start GitHub auto-push loop
            push_task = asyncio.create_task(self.github_publisher.auto_push_loop())

            # Update status to RUNNING
            self.current_status.status = ExecutionStateEnum.RUNNING

            while not self.is_complete():
                if self.should_pause():
                    self.current_status.status = ExecutionStateEnum.PAUSED
                    await self.wait_for_resume()
                    self.current_status.status = ExecutionStateEnum.RUNNING

                self.iteration += 1
                result = await self.execute_iteration(self.iteration)

                if result == IterationResult.SUCCESS:
                    self.success_criteria_met = True
                    break
                elif result == IterationResult.MAX_ITERATIONS_REACHED:
                    break
                elif result in [IterationResult.API_ERROR, IterationResult.COMMAND_ERROR]:
                    # Depending on config, we might stop or continue
                    if self.stop_on_first_error:
                        logger.error(f"Stopping due to error: {result}")
                        break

            # Stop GitHub auto-push loop
            self.github_publisher.stop_auto_push()
            push_task.cancel()
            try:
                await push_task
            except asyncio.CancelledError:
                pass

            # Finalize
            await self._finalize_execution()

            elapsed_time = time.time() - self.start_time
            return {
                "success": self.success_criteria_met,
                "iterations": self.iteration,
                "execution_time_seconds": elapsed_time,
                "errors": len(self.execution_errors)
            }

        except Exception as e:
            logger.critical(f"Fatal error in objective runner: {str(e)}")
            # await self.error_logger.log_critical_error(e, self.iteration, "fatal_runner_error")
            raise

    async def execute_iteration(self, iteration_num: int) -> IterationResult:
        """
        Executes a single iteration of the objective.
        """
        logger.info(f"Iteration {iteration_num}/{self.max_iterations} - START")

        try:
            # 1. ASSESS System State
            state = await self.state_assessor.get_system_state()
            state_dict = state.model_dump()

            # 2. BUILD Gemini Context
            # Load learnings
            learnings_raw = self.learnings_store.load_learnings()
            # To support formatted learnings in prompt, we pass them as part of learnings dict
            # or rely on ContextManager to fetch them? ContextManager is pure usually.
            # I will pass formatted patterns in learnings dict under a special key
            learnings_raw['formatted_patterns'] = self.learnings_store.get_formatted_patterns()

            prompt = self.context_manager.build_prompt(
                objective=self.objective,
                current_state=state_dict,
                iteration=iteration_num,
                history=self.execution_history[-5:],
                learnings=learnings_raw
            )

            # 3. CALL Gemini API
            response = await self.gemini_client.call_gemini(prompt)
            action_plan = self.gemini_client.parse_action_plan(response)

            # 4. EXECUTE Commands
            execution_results = []
            next_steps = ""

            if isinstance(action_plan, dict):
                # Fallback if parse returns dict
                actions = action_plan.get('actions', [])
                next_steps = action_plan.get('thoughts', '')
                # If actions is just strings:
                if actions and isinstance(actions[0], str):
                    commands = actions
                else:
                    commands = [a.get('command') for a in actions if a.get('command')]
            elif hasattr(action_plan, 'commands'):
                commands = action_plan.commands
                next_steps = action_plan.thoughts
            else:
                commands = []

            for cmd in commands:
                result = await self.action_executor.execute_command(cmd)
                execution_results.append(result)
                self.execution_history.append(result)

            # 5. EVALUATE Success
            evaluation = await self.criteria_evaluator.check_success(
                criteria=self.objective.success_criteria,
                current_state=state_dict
            )

            # 6. LOG Status
            # Prepare execution result object for reporter
            executed_actions_dicts = []
            for er in execution_results:
                executed_actions_dicts.append({
                    "command": er.command,
                    "exit_code": er.exit_code,
                    "output": er.stdout if er.stdout else er.stderr,
                    "duration_ms": er.duration_ms
                })

            # Simple namespace to act as an object
            execution_result_obj = SimpleNamespace(
                executed_actions=executed_actions_dicts,
                gemini_next_steps=next_steps
            )

            await self.reporter.update_status(
                iteration=iteration_num,
                execution_result=execution_result_obj,
                evaluation=evaluation
            )

            # 7. LEARN
            current_results = execution_results

            # If commands were successful (exit code 0), we record them as success patterns.
            success_patterns = PatternExtractor.extract_patterns(self.objective, current_results)
            for p in success_patterns:
                self.learnings_store.record_success(p.model_dump())

            # Failed approaches
            failed_patterns = PatternExtractor.extract_failed_approaches(self.objective, current_results)
            for p in failed_patterns:
                self.learnings_store.record_failure(p.model_dump())

            # Update applied learnings in reporter if needed
            # We can get last applied learnings from the prompt or learnings store if we tracked what we used
            # For now, we don't have explicit "what was applied" tracking from Gemini response,
            # but we can list recently successful patterns from the store.
            if hasattr(self.reporter, 'applied_learnings'):
                # Ideally this comes from what Gemini SAID it applied, or we just show top learnings available
                self.reporter.applied_learnings = self.learnings_store.load_learnings().get('patterns', [])[:3]

            if evaluation.success:
                return IterationResult.SUCCESS

            if iteration_num >= self.max_iterations:
                return IterationResult.MAX_ITERATIONS_REACHED

            return IterationResult.CONTINUE

        except Exception as e:
            logger.error(f"Error in iteration {iteration_num}: {e}")
            self.execution_errors.append(str(e))
            return IterationResult.UNEXPECTED_ERROR

    def is_complete(self) -> bool:
        if self.success_criteria_met:
            return True
        if self.iteration >= self.max_iterations:
            return True
        return False

    def should_pause(self) -> bool:
        # Check config for pause conditions
        if self.objective.configuration.pause_on_iteration == self.iteration + 1:
            return True
        return self.paused

    async def wait_for_resume(self):
        logger.info("Paused. Waiting for resume...")
        while self.paused:
            await asyncio.sleep(1)
        logger.info("Resumed.")

    async def _finalize_execution(self):
        self.current_status.status = ExecutionStateEnum.COMPLETED if self.success_criteria_met else ExecutionStateEnum.FAILED
        await self.github_publisher.push_updates(self.objective.id)
