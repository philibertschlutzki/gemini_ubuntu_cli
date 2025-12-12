
"""
src/core/objective_runner.py

The heart of the system - orchestrates the entire objective execution.
"""
import asyncio
import logging
import time
from datetime import datetime
from typing import Any, Dict, List

from src.ai.cost_tracker import CostTracker
from src.ai.gemini_async import GeminiClient
from src.ai.token_manager import TokenManager
from src.core.context_manager import ContextManager
from src.core.state_assessor import StateAssessor
from src.execution.action_executor import ActionExecutor
from src.execution.criteria_evaluator import CriteriaEvaluator
from src.learning.learnings_store import LearningsStore
from src.reporting.error_logger import ErrorLogger
from src.reporting.github_publisher import GitHubPublisher
from src.reporting.markdown_reporter import MarkdownReporter
from src.shared.config import settings
from src.shared.logger import setup_logging
from src.shared.models import (ExecutionResult, ExecutionStateEnum,
                               ExecutionStatus, ObjectiveSpec)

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

        # State tracking
        self.iteration = 0
        self.max_iterations = objective_spec.configuration.max_iterations
        self.stop_on_first_error = objective_spec.configuration.pause_after_error
        self.success_criteria_met = False
        self.start_time = time.time()
        self.execution_errors: List[str] = []
        self.execution_history: List[ExecutionResult] = []
        self.iteration_history: List[Dict[str, Any]] = []

        # Initialize components
        self.gemini_client = GeminiClient(api_key=settings.GEMINI_API_KEY)
        self.token_manager = TokenManager(
            max_tokens_per_objective=objective_spec.configuration.max_tokens)
        self.cost_tracker = CostTracker()
        self.context_manager = ContextManager()
        self.learnings_store = LearningsStore()
        self.state_assessor = StateAssessor()
        self.action_executor = ActionExecutor(
            timeout_seconds=objective_spec.configuration.command_timeout)
        self.criteria_evaluator = CriteriaEvaluator(
            self.gemini_client, action_executor=self.action_executor)
        self.reporter = MarkdownReporter(
            str(self.settings.RUNS_DIRECTORY), run_id)
        self.reporter.set_objective(self.objective)
        self.error_logger = ErrorLogger(
            f"{self.settings.RUNS_DIRECTORY}/{run_id}/error.log")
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

    async def run(self) -> Dict[str, Any]:
        """Main execution loop."""
        push_task = None
        iteration = 0
        try:
            self.github_publisher.initialize_run_structure()
            push_task = asyncio.create_task(
                self.github_publisher.auto_push_loop())
            self.current_status.status = ExecutionStateEnum.RUNNING

            if self.dry_run:
                logger.info("Dry run mode enabled. Skipping execution loop.")
                return {"success": True, "iterations": 0, "reason": "Dry run"}

            while iteration < self.max_iterations:
                iteration += 1
                self.iteration = iteration
                self.current_status.current_iteration = iteration
                self.current_status.progress = self.progress
                logger.info(
                    f"Starting iteration {iteration}/{self.max_iterations}")

                before_state = await self.state_assessor.assess()
                before_state_dict = before_state.model_dump(by_alias=True)
                learnings = self.learnings_store.get_relevant_patterns(self.objective.primary_goal)
                learnings['formatted_patterns'] = "" # Placeholder for now

                prompt = self.context_manager.build_prompt(
                    objective=self.objective,
                    current_state=before_state_dict,
                    iteration=iteration,
                    history=self.execution_history[-5:],
                    learnings=learnings
                )
                response = await self.gemini_client.call_gemini(prompt=prompt)
                action_plan_dict = self.gemini_client.parse_action_plan(
                    response)
                execution_results = await self._execute_with_retry(action_plan_dict)
                last_exec_result = execution_results[-1] if execution_results else None

                evaluation = await self.criteria_evaluator.evaluate_with_state(
                    objective=self.objective,
                    current_state=before_state_dict,
                    execution_result=last_exec_result
                )
                self.current_status.success_criteria_status = evaluation.criteria_results
                self.current_status.last_update = datetime.utcnow()

                await self.reporter.update_status(
                    status=self.current_status,
                    state=before_state_dict,
                    action_plan=action_plan_dict,
                    results=execution_results,
                    learnings=evaluation.details,
                    measurements={},
                    max_iterations=self.max_iterations
                )
                self.iteration_history.append({
                    'iteration': iteration,
                    'actions': action_plan_dict.get('actions', []) if isinstance(action_plan_dict, dict) else [],
                    'results': execution_results,
                    'evaluation': evaluation
                })

                elapsed_minutes = (time.time() - self.start_time) / 60
                max_time = getattr(
                    self.objective.configuration, 'max_time_minutes', None)
                if max_time and elapsed_minutes > max_time:
                    logger.error(
                        f"❌ Timeout: {elapsed_minutes:.1f}m > {max_time}m")
                    self.current_status.status = ExecutionStateEnum.FAILED
                    self.current_status.errors.append(
                        f"Timeout after {elapsed_minutes:.1f} minutes")
                    self._finalize()
                    return {"success": False, "error": "Timeout"}

                if evaluation.all_criteria_met:
                    logger.info(
                        f"✅ Objective completed in {iteration} iterations")
                    self.current_status.status = ExecutionStateEnum.COMPLETED
                    self._finalize()
                    return {"success": True, "iterations": iteration}

                if self.objective.configuration.pause_on_iteration and \
                   iteration == self.objective.configuration.pause_on_iteration:
                    logger.info(
                        f"Paused at iteration {iteration} as configured")
                    self.current_status.status = ExecutionStateEnum.PAUSED
                    self.paused = True
                    await self.wait_for_resume()
                    self.current_status.status = ExecutionStateEnum.RUNNING

                if self.objective.configuration.pause_after_error and \
                   any(r.exit_code != 0 for r in execution_results):
                    logger.warning(
                        f"Paused after error in iteration {iteration}")
                    self.current_status.status = ExecutionStateEnum.PAUSED
                    self.paused = True
                    await self.wait_for_resume()
                    self.current_status.status = ExecutionStateEnum.RUNNING

            logger.warning(
                f"❌ Max iterations ({self.max_iterations}) reached")
            self.current_status.status = ExecutionStateEnum.FAILED
            self._finalize()
            return {"success": False, "iterations": iteration}

        except Exception as e:
            logger.error(
                f"Fatal error in iteration {iteration}: {e}", exc_info=True)
            self.current_status.status = ExecutionStateEnum.FAILED
            self.current_status.errors.append(str(e))
            # A more generic error logging method would be better here.
            # For now, using what's available.
            self.error_logger.log_max_retries_exceeded(
                command="Fatal Error",
                iteration=iteration,
                attempts=1,
                last_error=str(e)
            )
            self._finalize()
            return {"success": False, "error": str(e)}

        finally:
            if push_task:
                push_task.cancel()
                try:
                    await push_task
                except asyncio.CancelledError:
                    pass
            logger.info("Execution finished")

    async def _execute_with_retry(self, action_plan: Dict[str, Any]) -> List[ExecutionResult]:
        """
        Execute actions from an action plan with retry logic.
        """
        results: List[ExecutionResult] = []
        actions = action_plan.get('actions', [])
        if not actions:
            logger.info("No actions to execute in the current plan.")
            return results

        max_retries = self.objective.configuration.max_retries

        for action in actions:
            command = action.get('command') if isinstance(
                action, dict) else action
            if not command:
                continue

            last_result = None
            for attempt in range(max_retries):
                logger.info(
                    f"Executing (attempt {attempt + 1}/{max_retries}): {command}")
                result = await self.action_executor.execute(command)
                last_result = result
                if result.exit_code == 0:
                    logger.info(f"Command successful: {command}")
                    results.append(result)
                    self.execution_history.append(result)
                    break
                else:
                    logger.warning(
                        f"Command failed (attempt {attempt + 1}/{max_retries}): {command}")
                    if result.stderr:
                        logger.warning(f"Stderr: {result.stderr.strip()}")
                    if attempt < max_retries - 1:
                        sleep_time = 2 ** attempt
                        logger.info(f"Retrying in {sleep_time} seconds...")
                        await asyncio.sleep(sleep_time)
            else:
                logger.error(
                    f"Command failed after {max_retries} attempts: {command}")
                if last_result:
                    results.append(last_result)
                    self.execution_history.append(last_result)
                if self.stop_on_first_error:
                    logger.info(
                        "Stopping execution due to error as configured.")
                    self.execution_errors.append(
                        f"Command '{command}' failed after {max_retries} retries.")
                    break
        return results

    def _finalize(self):
        """Cleanup on exit."""
        logger.info("Finalizing run...")
        pass

    @property
    def progress(self):
        """Calculate progress in percent."""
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
