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
from src.ai.token_manager import TokenManager
from src.ai.cost_tracker import CostTracker
from src.learning.learnings_store import LearningsStore
from src.learning.pattern_extractor import PatternExtractor
from src.shared.models import ExecutionStatus, ObjectiveSpec, ExecutionStateEnum, ExecutionResult, ActionPlan
from src.shared.exceptions import TokenLimitExceededException, CostLimitExceededException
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
        self.execution_errors = []
        self.execution_history: List[ExecutionResult] = []
        self.iteration_history: List[Dict[str, Any]] = []
        self.retry_count = 0
        self.last_github_push_time = 0

        # Initialize components
        api_key = config.get('GEMINI_API_KEY')
        if not api_key and settings:
            api_key = settings.GEMINI_API_KEY

        self.gemini_client = GeminiClient(api_key=api_key)
        self.token_manager = TokenManager(max_tokens_per_objective=objective_spec.configuration.max_tokens)
        self.cost_tracker = CostTracker()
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
            branch=config.get('github_branch', 'main'),
            run_id=self.run_id,
            objective_name=self.objective.title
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
        """Main execution loop - vollständig implementieren"""

        try:
            # Initialize structure
            self.github_publisher.initialize_run_structure()

            # Start GitHub auto-push loop
            push_task = asyncio.create_task(self.github_publisher.auto_push_loop())

        self.current_status.status = ExecutionStateEnum.RUNNING

        try:
            while iteration < self.max_iterations:
                iteration += 1
                self.iteration = iteration
                self.current_status.current_iteration = iteration
                self.current_status.progress = self.progress

                logger.info(f"Starting iteration {iteration}/{self.max_iterations}")

                # 3a. ASSESS: System-State sammeln
                # The prompt uses 'state_assessor.get_state()', but the file has 'assess()' or 'get_system_state()'
                # 'state_assessor.py' I read has 'assess()'. The existing 'objective_runner.py' used 'get_system_state()'.
                # I will use 'assess()' as it seems to be the main method in the file I read.
                before_state = await self.state_assessor.assess()
                before_state_dict = before_state.model_dump()

                # 3b. BUILD: Gemini-Kontext mit Learnings
                learnings = self.learnings_store.load_learnings()
                learnings['formatted_patterns'] = self.learnings_store.get_formatted_patterns()

                prompt = self.context_manager.build_prompt(
                    objective=self.objective,
                    current_state=before_state_dict,
                    iteration=iteration,
                    history=self.execution_history[-5:],
                    learnings=learnings
                )

                # 3c. CALL: Gemini API
                response = await self.gemini_client.call_gemini(
                    prompt=prompt
                )

                # 3d. PARSE: Action-Plan extrahieren
                action_plan_dict = self.gemini_client.parse_action_plan(response)

                # Convert dict to ActionPlan object if needed for logging, but executor handles dicts mostly.
                # Let's keep it as dict or simple list of commands for execution.
                # The prompt implies 'action_plan' object.
                # I will create a temporary object for consistency if needed, but dict is fine for internal use.

                # 3e. EXECUTE: Befehle ausführen (max 3x Retry)
                execution_results = await self._execute_with_retry(action_plan_dict)

                # Determine 'execution_result' for evaluation.
                # The prompt implies a single result object but we might have multiple commands.
                # Usually we pass the result of the LAST command or the aggregate.
                # I will pass the last result if any, or a dummy one.
                last_exec_result = execution_results[-1] if execution_results else None

                # 3f. EVALUATE: Kriterien via Gemini prüfen
                # I updated CriteriaEvaluator to have evaluate_with_state.
                evaluation = await self.criteria_evaluator.evaluate_with_state(
                    objective=self.objective,
                    current_state=before_state_dict,
                    execution_result=last_exec_result
                )

                # 3g. LOG: Status.md + error.log aktualisieren
                self.current_status.success_criteria_status = evaluation.criteria_results
                self.current_status.last_update = datetime.utcnow()

                await self.reporter.update_status(
                    status=self.current_status,
                    state=before_state_dict,
                    action_plan=action_plan_dict,
                    results=execution_results,
                    learnings=evaluation.details,
                    measurements={}, # populated by evaluation details implicitly?
                    max_iterations=self.max_iterations
                )

                # Append to history (Detailed)
                self.iteration_history.append({
                    'iteration': iteration,
                    'actions': action_plan_dict.get('actions', []) if isinstance(action_plan_dict, dict) else [],
                    'results': execution_results,
                    'evaluation': evaluation
                })

                # 3h. PERSIST: GitHub Auto-Push (handled by async task, but we can trigger manual if needed)

                # 3i. CHECK: Ziel erreicht? Abbruch-Bedingungen?

                # Timeout Check
                elapsed_minutes = (time.time() - self.start_time) / 60
                max_time = getattr(self.objective.configuration, 'max_time_minutes', None)
                if max_time and elapsed_minutes > max_time:
                    logger.error(f"❌ Timeout: {elapsed_minutes:.1f}m > {max_time}m")
                    self.current_status.status = ExecutionStateEnum.FAILED
                    self.current_status.errors.append(f"Timeout after {elapsed_minutes:.1f} minutes")
                    self._finalize()
                    return {"success": False, "error": "Timeout"}

                if evaluation.all_criteria_met:
                    logger.info(f"✅ Objective completed in {iteration} iterations")
                    self.current_status.status = ExecutionStateEnum.COMPLETED
                    self._finalize()
                    return {"success": True, "iterations": iteration}

                # Pause Handling
                if self.objective.configuration.pause_on_iteration and iteration == self.objective.configuration.pause_on_iteration:
                    logger.info(f"Paused at iteration {iteration} as configured")
                    self.current_status.status = ExecutionStateEnum.PAUSED
                    self.paused = True
                    await self.wait_for_resume()
                    self.current_status.status = ExecutionStateEnum.RUNNING

                if self.objective.configuration.pause_after_error and any(r.exit_code != 0 for r in execution_results):
                    logger.warning(f"Paused after error in iteration {iteration}")
                    self.current_status.status = ExecutionStateEnum.PAUSED
                    self.paused = True
                    await self.wait_for_resume()
                    self.current_status.status = ExecutionStateEnum.RUNNING

            logger.warning(f"❌ Max iterations ({self.max_iterations}) reached")
            self.current_status.status = ExecutionStateEnum.FAILED
            self._finalize()
            return {"success": False, "iterations": iteration}

        except Exception as e:
            logger.error(f"Fatal error in iteration {iteration}: {str(e)}")
            # self.error_logger.log_critical(str(e), iteration) # Method name might differ
            self._finalize()
            return {"success": False, "error": str(e)}

        finally:
            # Cleanup
            if 'push_task' in locals() and push_task:
                push_task.cancel()
                try:
                    await push_task
                except asyncio.CancelledError:
                    pass
            logger.info("Execution finished")

    async def _execute_with_retry(self, action_plan: Dict[str, Any]) -> List[ExecutionResult]:
        """
        Execute actions with retry logic.
        """
        results = []
        actions = action_plan.get('actions', [])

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
            # Token Counting
            input_token_count = self.token_manager.count_input_tokens(prompt)

            response = await self.gemini_client.call_gemini(prompt)

            output_token_count = self.token_manager.count_output_tokens(response)

            # Cost Calculation
            cost = self.cost_tracker.calculate_cost(input_token_count, output_token_count)
            logger.info(f"API Call cost: ${cost:.4f}, Total: ${self.cost_tracker.total_cost:.2f}")

            # Check Limits
            if not self.token_manager.check_limit():
                raise TokenLimitExceededException(
                    f"Token limit exceeded: {self.token_manager.tokens_used}/{self.token_manager.max_tokens_per_objective}"
                )

            if not self.cost_tracker.check_limit():
                raise CostLimitExceededException(
                    f"Cost limit exceeded: ${self.cost_tracker.total_cost:.2f}/${self.cost_tracker.cost_limit_usd:.2f}"
                )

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

        for action in commands:
            cmd = action.get('command')
            if not cmd:
                continue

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

                if result.exit_code == 0:
                    results.append(result)
                    self.execution_history.append(result)
                    break
                else:
                    logger.warning(f"Command failed (attempt {attempts}/{max_retries}): {cmd}")
                    if attempts == max_retries:
                        results.append(result)
                        self.execution_history.append(result)
                        # Error logging?
                    else:
                        await asyncio.sleep(2 ** attempts) # Exponential backoff

        return results

    async def _auto_push_to_github(self):
        """Push status.md, error.log, dashboard.md alle 10 Minuten zu GitHub"""

            # Update applied learnings in reporter if needed
            # We can get last applied learnings from the prompt or learnings store if we tracked what we used
            # For now, we don't have explicit "what was applied" tracking from Gemini response,
            # but we can list recently successful patterns from the store.
            if hasattr(self.reporter, 'applied_learnings'):
                # Ideally this comes from what Gemini SAID it applied, or we just show top learnings available
                self.reporter.applied_learnings = self.learnings_store.load_learnings().get('patterns', [])[:3]

            if evaluation.success:
                return IterationResult.SUCCESS

                # Update files to push - delegating to GitHubPublisher which knows paths
                await self.github_publisher.push_updates(self.objective.id or self.run_id)

                logger.info("✅ GitHub push completed")

            except asyncio.CancelledError:
                logger.info("GitHub push task cancelled")
                break
            except Exception as e:
                logger.error(f"❌ GitHub push failed: {str(e)}")
                # Nicht kritisch - weitermachen

    def _finalize(self):
        """Cleanup beim Beenden"""
        # Final Push
        asyncio.create_task(self.github_publisher.push_updates(self.objective.id or self.run_id))

    @property
    def progress(self):
        """Berechne Progress in Prozent"""
        if self.max_iterations == 0:
            return 0
        return min(100, int((self.iteration / self.max_iterations) * 100))

    async def wait_for_resume(self):
        logger.info("Paused. Waiting for resume...")
        while self.paused:
            await asyncio.sleep(1)
        logger.info("Resumed.")

    def resume(self):
        self.paused = False
