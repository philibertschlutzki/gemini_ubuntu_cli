
"""
src/core/objective_runner.py

The heart of the system - orchestrates the entire objective execution.
"""
import asyncio
import json
import logging
import re
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

import psutil
from src.ai.cost_tracker import CostTracker
from src.ai.gemini_async import GeminiClient
from src.ai.token_manager import TokenManager
from src.core.context_manager import ContextManager
from src.core.state_assessor import StateAssessor
from src.execution.action_executor import ActionExecutor
from src.execution.criteria_evaluator import CriteriaEvaluator, CriteriaEvaluation
from src.learning.learnings_store import LearningsStore
from src.learning.pattern_extractor import PatternExtractor
from src.reporting.dashboard_generator import DashboardGenerator
from src.reporting.error_logger import ErrorLogger
from src.reporting.github_publisher import GitHubPublisher
from src.reporting.markdown_reporter import MarkdownReporter
from src.shared.config import settings
from src.shared.exceptions import ActionParsingError, AssessmentError
from src.shared.logger import setup_logging
from src.shared.models import (ExecutionResult, ExecutionStateEnum,
                               ExecutionStatus, ObjectiveSpec, ProcessMetric,
                               ServiceStatus, SystemState)

logger = setup_logging(__name__)


class ObjectiveRunner:
    """
    Main execution orchestrator.
    """

    def __init__(
        self,
        objective_spec: ObjectiveSpec,
        settings: "Settings",
        run_id: str,
        dry_run: bool = False
    ):
        self.objective = objective_spec
        self.settings = settings
        self.run_id = run_id
        self.dry_run = dry_run

        # Determine run directory
        self.run_dir = Path(settings.RUNS_DIRECTORY) / run_id

        # State tracking
        self.iteration = 0
        self.max_iterations = objective_spec.configuration.max_iterations
        self.stop_on_first_error = objective_spec.configuration.pause_after_error
        self.success_criteria_met = False
        self.start_time = time.time()
        self.execution_errors: List[str] = []
        self.execution_history: List[Dict[str, Any]] = []
        self.iteration_history: List[Dict[str, Any]] = []

        # Initialize components
        self.gemini_client = GeminiClient(api_key=settings.GEMINI_API_KEY)
        self.token_manager = TokenManager(
            max_tokens_per_objective=objective_spec.configuration.max_tokens)
        self.cost_tracker = CostTracker()
        self.learnings_store = LearningsStore()
        self.context_manager = ContextManager(self.learnings_store)
        self.state_assessor = StateAssessor()
        self.pattern_extractor = PatternExtractor(self.gemini_client)

        self.error_logger = ErrorLogger(
            f"{self.settings.RUNS_DIRECTORY}/{run_id}/error.log")

        self.action_executor = ActionExecutor(
            timeout_seconds=objective_spec.configuration.command_timeout,
            max_retries=objective_spec.configuration.max_retries,
            error_logger=self.error_logger
        )

        self.criteria_evaluator = CriteriaEvaluator(
            self.gemini_client, action_executor=self.action_executor)

        self.reporter = MarkdownReporter(
            str(self.settings.RUNS_DIRECTORY), run_id)
        self.reporter.set_objective(self.objective)

        self.github_publisher = GitHubPublisher(
            repo_path=str(self.settings.BASE_DIR),
            github_token=self.settings.GITHUB_TOKEN or "",
            branch=settings.GITHUB_BRANCH,
            run_id=self.run_id,
            objective_name=self.objective.title
        )
        self.current_status = ExecutionStatus(
            objective_id=objective_spec.id or run_id,
            start_time=datetime.now(),
            current_iteration=0,
            status=ExecutionStateEnum.PENDING,
            progress=0.0
        )
        self.paused = False
        self.execution_timer = self.ExecutionTimer()

    class ExecutionTimer:
        def __init__(self):
            self.start_time = time.time()

        def elapsed(self):
            return time.time() - self.start_time

    async def assess(self) -> SystemState:
        """
        Gather comprehensive system state using StateAssessor.
        """
        try:
            state = await self.state_assessor.assess(action_executor=self.action_executor)

            logger.info(f"System assessment complete: CPU={state.cpu_percent}%, "
                       f"Memory={state.memory_percent}%, Disk={state.disk_percent}%")

            return state

        except Exception as e:
            logger.error(f"Assessment failed: {str(e)}", exc_info=True)
            raise AssessmentError(f"Failed to assess system state: {str(e)}")

    async def take_snapshot(self, label: str = "current") -> Dict[str, Any]:
        """
        Take a system state snapshot for comparison.
        """
        filepath = await self.state_assessor.create_snapshot(
            label=label,
            run_dir=str(self.run_dir),
            action_executor=self.action_executor
        )

        with open(filepath, 'r') as f:
            snapshot = json.load(f)

        return snapshot

    async def compare_snapshots(self, before_label: str, after_label: str) -> Dict[str, Any]:
        """
        Compare two snapshots and compute deltas.

        Returns:
            Comparison with percentage changes
        """
        snapshots_dir = self.run_dir / "snapshots"

        try:
            with open(snapshots_dir / f"{before_label}.json") as f:
                before = json.load(f)
            with open(snapshots_dir / f"{after_label}.json") as f:
                after = json.load(f)

            return {
                "cpu_change": after["cpu_percent"] - before["cpu_percent"],
                "memory_change": after["memory_percent"] - before["memory_percent"],
                "memory_used_change_mb": after["memory_used_mb"] - before["memory_used_mb"],
                "disk_change": after["disk_percent"] - before["disk_percent"],
                "network_sent_change": after["network_bytes_sent"] - before["network_bytes_sent"],
                "network_recv_change": after["network_bytes_recv"] - before["network_bytes_recv"],
            }
        except FileNotFoundError:
            logger.warning(f"Could not find snapshots to compare: {before_label} vs {after_label}")
            return {}

    async def build_gemini_context(self, iteration: int) -> str:
        """
        Build comprehensive context for Gemini including learnings.
        Uses ContextManager to build context.
        """
        # 1. Get current system state
        current_state = await self.assess()

        # 2. Build context using ContextManager
        context = self.context_manager.build_context(
            objective=self.objective,
            iteration=iteration,
            state=current_state,
            history=self.execution_history
        )

        return context

    async def parse_and_execute_action(self, gemini_response: str, iteration: int) -> Dict[str, Any]:
        """
        Parse Gemini response and execute actions.

        Returns:
            Execution result with commands, outputs, and success status
        """
        # 1. Parse JSON from response
        try:
            # Find JSON in response
            json_match = re.search(r'\{.*\}', gemini_response, re.DOTALL)
            if not json_match:
                raise ActionParsingError("No JSON found in response")

            action_plan = json.loads(json_match.group())
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse Gemini response: {str(e)}")
            raise ActionParsingError(f"Invalid JSON: {str(e)}")

        # 2. Extract and validate command
        command = action_plan.get('next_action', '').strip()
        explanation = action_plan.get('explanation', '')
        if not command:
            raise ActionParsingError("No command in action plan")

        logger.info(f"Iteration {iteration}: Executing: {command}")
        logger.info(f"Explanation: {explanation}")

        # 3. Execute with retry
        # Pass current_iteration to executor for better logging if supported
        self.action_executor.current_iteration = iteration

        execution_result = await self.action_executor.execute(
            command=command,
            timeout=self.objective.configuration.command_timeout,
            max_retries=self.objective.configuration.max_retries
        )

        # 4. Log result
        result_dict = {
            "iteration": iteration,
            "action": command,
            "explanation": explanation,
            "expected_outcome": action_plan.get('expected_outcome', ''),
            "exit_code": execution_result.exit_code,
            "stdout": execution_result.stdout,
            "stderr": execution_result.stderr,
            "duration_seconds": execution_result.duration_ms / 1000.0,
            "retries": execution_result.retry_attempt,
            "success": execution_result.exit_code == 0,
            "timestamp": datetime.utcnow().isoformat()
        }

        # Store in history
        self.execution_history.append(result_dict)

        return result_dict

    async def evaluate_success(self, iteration: int) -> CriteriaEvaluation:
        """
        Evaluate if success criteria are met using CriteriaEvaluator.

        Returns:
            CriteriaEvaluation object
        """
        current_state = await self.assess()

        evaluation_result = await self.criteria_evaluator.check_success(
            criteria=self.objective.success_criteria,
            current_state=current_state.model_dump() # check_success expects dict
        )

        # Store latest evaluation result for use in learnings or status updates
        self.last_evaluation = evaluation_result

        return evaluation_result

    async def extract_and_store_learnings(self):
        """Extract learnings from the run using PatternExtractor."""
        try:
            logger.info("Extracting learnings from successful actions...")
            for i, item in enumerate(self.execution_history):
                # We look for successful actions (exit code 0)
                if item.get("exit_code") == 0 and item.get("success", False):
                    # Use real evaluation data if available
                    evaluation = {"improvement_percentage": 100} # Default

                    # If we have criteria results that improved, we could infer better metrics here
                    # For now, we stick to basic success signal but could be enhanced with before/after metric comparison

                    action_context = {
                        "command": item.get("action"),
                        "explanation": item.get("explanation")
                    }

                    result_context = {
                        "success": True,
                        "output": item.get("stdout")
                    }

                    pattern = await self.pattern_extractor.extract_pattern_from_success(
                        objective=self.objective.title,
                        iteration=item.get("iteration"),
                        action=action_context,
                        result=result_context,
                        evaluation=evaluation
                    )

                    if pattern:
                        self.learnings_store.add_successful_pattern(pattern)
                        logger.info(f"Stored pattern: {pattern.get('pattern')}")

        except Exception as e:
            logger.error(f"Failed to extract learnings: {str(e)}")

    async def run(self) -> Dict[str, Any]:
        """
        Execute objective with full closed-loop control.

        Main execution loop:
        1. Load objective
        2. Take initial snapshot
        3. Loop (max iterations):
            a. Assess system state
            b. Build Gemini context with learnings
            c. Call Gemini API for action plan
            d. Parse and execute action
            e. Evaluate success criteria
            f. Log to status.md
            g. Check termination conditions
        4. Finalize and report

        Returns:
            ExecutionResult with success status and metrics
        """
        logger.info(f"Starting objective: {self.objective.title}")

        # Take initial snapshot
        await self.take_snapshot("before")

        # Initialize run structure
        self.github_publisher.initialize_run_structure()

        # Use start_auto_push_scheduler as requested
        # Note: We need to handle this task properly.
        # Ensure GitHubPublisher methods are async if we await them or create tasks.
        # Assuming start_auto_push_scheduler is an async method in GitHubPublisher (it was mentioned in memory)
        push_task = asyncio.create_task(self.github_publisher.start_auto_push_scheduler())

        iteration = 0
        max_iterations = self.objective.configuration.max_iterations
        success = False
        evaluation_result = None

        try:
            while iteration < max_iterations:
                iteration += 1
                logger.info(f"\n{'='*60}")
                logger.info(f"ITERATION {iteration}/{max_iterations}")
                logger.info(f"{'='*60}\n")

                # 3a. Assess system state
                logger.info("3a. Assessing system state...")
                try:
                    current_state = await self.assess()
                except AssessmentError as e:
                    logger.error(f"Assessment failed: {str(e)}")
                    self.error_logger.log_error(iteration, "ASSESSMENT_FAILED", str(e))
                    await self.reporter.update_status(iteration, {}, CriteriaEvaluation(success=False, met_criteria=[], metrics={}))
                    continue

                # 3b. Build Gemini context
                logger.info("3b. Building Gemini context with learnings...")
                context = await self.build_gemini_context(iteration)

                # 3c. Call Gemini
                logger.info("3c. Calling Gemini API...")
                try:
                    gemini_response = await self.gemini_client.call_gemini(prompt=context)
                except Exception as e:
                    logger.error(f"Gemini API failed: {str(e)}")
                    self.error_logger.log_error(iteration, "API_ERROR", str(e))
                    break  # Stop on API error

                # 3d. Parse and execute
                logger.info("3d. Parsing action plan and executing...")
                exec_result_dict = {}
                try:
                    exec_result_dict = await self.parse_and_execute_action(gemini_response, iteration)
                except ActionParsingError as e:
                    logger.error(f"Action parsing failed: {str(e)}")
                    self.error_logger.log_error(iteration, "PARSING_ERROR", str(e))
                    continue

                # 3e. Evaluate criteria
                logger.info("3e. Evaluating success criteria...")
                evaluation_result = await self.evaluate_success(iteration)
                success = evaluation_result.success

                # 3f. Log to status.md via Reporter
                logger.info("3f. Updating status...")

                # Create a structure that MarkdownReporter expects
                # It seems MarkdownReporter expects 'execution_result' to have 'executed_actions'
                # But here we have 'exec_result_dict' for the single action executed in this iteration.

                class ExecResultWrapper:
                    def __init__(self, action):
                        self.executed_actions = [
                            {
                                'command': action.get('action'),
                                'exit_code': action.get('exit_code'),
                                'output': action.get('stdout'),
                                'duration_ms': int(action.get('duration_seconds', 0) * 1000)
                            }
                        ]
                        self.gemini_next_steps = action.get('explanation')

                await self.reporter.update_status(
                    iteration,
                    ExecResultWrapper(exec_result_dict),
                    evaluation_result
                )

                # 3g. Check termination
                if success:
                    logger.info("✅ All success criteria met!")
                    if self.objective.configuration.success_mode == "iterate_endless":
                        logger.info("🔄 success_mode='iterate_endless': Continuing execution...")
                    else:
                        logger.info("🎉 Objective complete.")
                        break

                # Check token limit
                if self.gemini_client.tokens_used > self.objective.configuration.max_tokens:
                    logger.warning("Token limit exceeded")
                    break

                # Check pause condition
                if (self.objective.configuration.pause_on_iteration and
                    iteration % self.objective.configuration.pause_on_iteration == 0):
                    logger.info(f"Pausing after iteration {iteration} as configured")
                    break

                # Brief delay between iterations
                await asyncio.sleep(1)

        except Exception as e:
            logger.error(f"Unexpected error in main loop: {str(e)}", exc_info=True)
            self.error_logger.log_error(iteration, "CRITICAL", str(e))

        finally:
             if push_task:
                push_task.cancel()
                try:
                    await push_task
                except asyncio.CancelledError:
                    pass

        # 4. Finalize
        logger.info("\nFinalizing execution...")
        await self.take_snapshot("after")
        comparison = await self.compare_snapshots("before", "after")

        # Extract learnings
        await self.extract_and_store_learnings()

        # Update Dashboard
        try:
            logger.info("Updating Dashboard...")
            DashboardGenerator().generate_dashboard()
        except Exception as e:
            logger.error(f"Failed to generate dashboard: {e}")

        # Final Push to GitHub
        try:
            logger.info("Pushing final updates to GitHub...")
            await self.github_publisher.push_updates(self.objective.title)
        except Exception as e:
            logger.error(f"Failed to push final updates: {e}")

        result = {
            "objective_id": self.objective.title,
            "success": success,
            "iterations": iteration,
            "total_time_seconds": self.execution_timer.elapsed(),
            "tokens_used": self.gemini_client.tokens_used,
            "execution_history": self.execution_history,
            "snapshots": comparison
        }

        logger.info(f"\n✅ Execution complete: {iteration} iterations, "
                   f"Success: {success}, Tokens: {self.gemini_client.tokens_used}")

        return result
