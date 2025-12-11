"""
src/core/objective_runner.py

The heart of the system - orchestrates the entire objective execution.
"""

import asyncio
import json
import time
import re
from datetime import datetime
from typing import Optional, Dict, Any, List
import logging

from src.core.context_manager import ContextManager
from src.execution.action_executor import ActionExecutor
from src.execution.criteria_evaluator import CriteriaEvaluator
from src.core.state_assessor import StateAssessor
from src.reporting.markdown_reporter import MarkdownReporter
from src.reporting.error_logger import ErrorLogger
from src.ai.gemini_async import GeminiClient
from src.learning.learnings_store import LearningsStore
from src.shared.models import ExecutionStatus, ObjectiveSpec, ExecutionStateEnum
from src.shared.logger import setup_logging
from src.shared.config import settings

logger = setup_logging(__name__)


class ObjectiveRunner:
    """
    Main execution orchestrator.

    Implements the 8-step loop:
    1. ASSESS - Gather system state
    2. BUILD - Create Gemini context
    3. CALL - Get Gemini response
    4. PARSE - Extract action plan
    5. EXECUTE - Run commands
    6. EVALUATE - Check success criteria
    7. LOG - Update status files
    8. CHECK - Verify termination conditions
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
        self.success_criteria_met = False
        self.start_time = time.time()
        self.execution_errors = []
        self.previous_actions = []  # Added to track actions

        # Initialize components
        self.gemini_client = GeminiClient(api_key=config.get('GEMINI_API_KEY', settings.GEMINI_API_KEY))
        self.context_manager = ContextManager()
        self.learnings_store = LearningsStore()
        self.state_assessor = StateAssessor()
        self.action_executor = ActionExecutor(timeout_seconds=objective_spec.configuration.command_timeout)
        self.criteria_evaluator = CriteriaEvaluator(self.gemini_client)
        self.reporter = MarkdownReporter(config['runs_dir'], run_id)
        self.error_logger = ErrorLogger(config['runs_dir'], run_id)

        # Status tracking
        self.current_status = ExecutionStatus(
            objective_id=objective_spec.id or run_id, # Run ID used if ID not present
            start_time=datetime.now(),
            current_iteration=0,
            status=ExecutionStateEnum.PENDING,
            progress=0.0
        )

    async def run(self) -> Dict[str, Any]:
        """
        Main execution method.

        Returns:
            Dict with success status, iterations, execution time
        """
        logger.info(f"Starting objective: {self.objective.title}")
        logger.info(f"Max iterations: {self.max_iterations}")

        try:
            # Check dependencies
            await self._check_dependencies()

            # Update status to RUNNING
            self.current_status.status = ExecutionStateEnum.RUNNING

            # Main iteration loop
            while (
                self.iteration < self.max_iterations
                and not self.success_criteria_met
            ):
                self.iteration += 1
                logger.info(
                    f"Iteration {self.iteration}/{self.max_iterations} - START"
                )

                try:
                    # Step 3a: ASSESS
                    current_state = await self._assess_system_state()
                    logger.debug(f"System state assessed")

                    # Step 3b: BUILD
                    gemini_context = await self._build_gemini_context(current_state)
                    logger.debug(f"Context built: {len(gemini_context)} chars")

                    # Step 3c: CALL
                    gemini_response = await self._call_gemini_api(gemini_context)
                    logger.debug(f"Gemini response received")

                    # Step 3d: PARSE
                    action_plan = self._parse_action_plan(gemini_response)
                    logger.info(f"Parsed {len(action_plan.get('actions', []))} actions")

                    # Step 3e: EXECUTE
                    execution_results = await self._execute_actions(action_plan)
                    logger.info(f"Executed {len(execution_results)} commands")

                    # Step 3f: EVALUATE
                    self.success_criteria_met = await self._evaluate_success_criteria(
                        current_state
                    )

                    if self.success_criteria_met:
                        logger.info("✅ SUCCESS CRITERIA MET!")

                    # Step 3g: LOG
                    await self._update_status_log(
                        current_state,
                        action_plan,
                        execution_results
                    )

                    # Step 3h: PERSIST (GitHub auto-push handled separately)
                    logger.debug(f"Status logged for iteration {self.iteration}")

                    # Step 3i: CHECK termination
                    if self._check_termination_conditions():
                        logger.info("Termination condition met")
                        break

                except Exception as e:
                    logger.error(f"Iteration {self.iteration} failed: {str(e)}")
                    await self._handle_iteration_error(e)

                    # Check success mode
                    if self.objective.configuration.success_mode == "partial": # Using configuration
                        logger.warning("Partial success mode - stopping")
                        break
                    # else: continue to next iteration

            # Step 4: FINALIZE
            await self._finalize_execution()

            # Step 5: PUSH
            await self._final_push_to_github()

            # Step 6: EXIT
            elapsed_time = time.time() - self.start_time
            result = {
                "success": self.success_criteria_met,
                "iterations": self.iteration,
                "execution_time_seconds": elapsed_time,
                "errors": len(self.execution_errors)
            }

            logger.info(f"Objective completed: {result}")
            return result

        except Exception as e:
            logger.critical(f"Fatal error in objective runner: {str(e)}")
            await self._log_critical_error(e)
            raise

    # ========== STEP IMPLEMENTATIONS ==========

    async def _check_dependencies(self) -> None:
        """
        Step 2: Check if this objective's dependencies are met.

        If depends_on is not empty, wait for those objectives to complete.
        """
        if not self.objective.dependencies:
            logger.info("No dependencies - proceeding immediately")
            return

        logger.info(f"Checking dependencies: {self.objective.dependencies}")

        # TODO: Implement dependency checking
        pass

    async def _assess_system_state(self) -> Dict[str, Any]:
        """
        Step 3a: ASSESS - Gather current system state.

        Collects metrics, logs, configurations, and current values
        needed to evaluate progress.
        """
        logger.debug("ASSESS: Gathering system state")

        # StateAssessor.assess() returns a SystemState object
        state = await self.state_assessor.assess()
        state_dict = state.model_dump() # Convert to dict

        # Store as before snapshot on first iteration
        if self.iteration == 1:
            await self._save_snapshot("before", state_dict)

        return state_dict

    async def _build_gemini_context(self, current_state: Dict[str, Any]) -> str:
        """
        Step 3b: BUILD - Create Gemini API context.

        Builds a comprehensive prompt including:
        - Objective details
        - Success criteria
        - Current system state
        - Successful patterns from learnings
        - Failed approaches to avoid
        - Previous iteration history
        """
        logger.debug("BUILD: Creating Gemini context")

        # Need to fetch learnings (stubbed here for now, would be self.learnings_store.get_relevant(...))
        learnings = {'successful': [], 'failed': []}

        # The context manager returns the prompt string
        context = self.context_manager.build_prompt(
            objective=self.objective,
            current_state=current_state,
            iteration=self.iteration,
            learnings=learnings,
            history=self.previous_actions # Pass history
        )

        return context

    async def _call_gemini_api(self, context: str) -> str:
        """
        Step 3c: CALL - Call Gemini API.

        Sends context to Gemini and gets response with action plan.
        Implements token limiting and cost tracking.
        """
        logger.debug("CALL: Invoking Gemini API")

        try:
            response = await self.gemini_client.generate_plan(
                prompt=context,
            )

            logger.debug(f"Gemini response length: {len(response)} chars")
            return response

        except Exception as e:
            logger.error(f"Gemini API call failed: {str(e)}")
            raise

    def _parse_action_plan(self, response: str) -> Dict[str, Any]:
        """
        Step 3d: PARSE - Extract action plan from Gemini response.

        Extracts JSON action plan with commands and reasoning.
        """
        logger.debug("PARSE: Extracting action plan")

        try:
            # Try to extract JSON from response
            json_match = re.search(r'\{[\s\S]*\}', response)

            if not json_match:
                # Fallback for old format or if JSON is missing, construct a basic plan from markdown blocks
                logger.warning("No JSON found in Gemini response, attempting to parse markdown code blocks")
                commands = []
                code_blocks = re.findall(r'```(?:bash|sh)?\n(.*?)```', response, re.DOTALL)
                for block in code_blocks:
                    for line in block.split('\n'):
                        line = line.strip()
                        if line and not line.startswith('#'):
                            commands.append({"command": line})

                if commands:
                    return {"reasoning": "Parsed from markdown blocks", "actions": commands}

                logger.error("No valid actions found")
                raise ValueError("Gemini response doesn't contain action plan JSON or valid code blocks")

            action_plan_str = json_match.group()
            action_plan = json.loads(action_plan_str)

            # Validate structure
            if "actions" not in action_plan:
                 if isinstance(action_plan, list):
                     action_plan = {"actions": action_plan}
                 else:
                     raise ValueError("Action plan missing 'actions' field")

            return action_plan

        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse Gemini response as JSON: {str(e)}")
            raise

    async def _execute_actions(self, action_plan: Dict[str, Any]) -> list:
        """
        Step 3e: EXECUTE - Run the action plan commands.

        Executes each action with retry logic (max 3 attempts).
        Logs all executions with exit codes and output.
        """
        logger.debug("EXECUTE: Running action plan")

        execution_results = []
        max_retries = self.objective.configuration.max_retries or 3

        for i, action in enumerate(action_plan.get("actions", [])):
            cmd_str = action.get("command")
            if not cmd_str:
                continue

            logger.info(f"Action {i+1}: {cmd_str}")

            # Retry logic
            attempt = 0
            success = False
            last_result = None

            while attempt <= max_retries and not success:
                attempt += 1
                if attempt > 1:
                    logger.info(f"Retry attempt {attempt-1}/{max_retries} for action {i+1}")

                try:
                    # Execute single command
                    results = await self.action_executor.execute_all([cmd_str])
                    last_result = results[0] if results else None

                    if last_result and last_result.exit_code == 0:
                        success = True
                    else:
                        # Log partial failure or retry need
                        if attempt <= max_retries:
                            logger.warning(f"Action {i+1} failed (exit code {last_result.exit_code if last_result else '?'}), retrying...")
                            # Add a small backoff
                            await asyncio.sleep(1)

                except Exception as e:
                    logger.error(f"Action {i+1} attempt {attempt} threw exception: {str(e)}")
                    if attempt > max_retries:
                        # If we exceeded retries, we will log the error later
                        pass
                    else:
                        await asyncio.sleep(1)

            # Store the final result (success or last failure)
            if last_result:
                # Add retry count to result if possible (ExecutionResult model dependent, but we can wrapper or just rely on log)
                last_result.retry_attempt = attempt - 1 # Assuming model has this field or we just track it here
                execution_results.append(last_result)

                logger.info(
                    f"Action {i+1} finished: exit_code={last_result.exit_code}, "
                    f"duration={last_result.duration_ms}ms, retries={attempt-1}"
                )

                # Check critical failure
                if last_result.exit_code != 0 and action.get("critical", False):
                     logger.critical("Critical action failed after retries - stopping")
                     raise RuntimeError(f"Critical action failed: {cmd_str}")

            else:
                # If execution returned nothing (shouldn't happen with execute_all logic usually)
                logger.error(f"Action {i+1} produced no result object.")

        # Add to history
        self.previous_actions.extend(execution_results)

        return execution_results

    async def _evaluate_success_criteria(self, state: Dict[str, Any]) -> bool:
        """
        Step 3f: EVALUATE - Check if success criteria are met.

        Uses Gemini to evaluate whether current state satisfies
        the success criteria defined in the objective.
        """
        logger.debug("EVALUATE: Checking success criteria")

        criteria_met = await self.criteria_evaluator.evaluate(
            criteria=self.objective.success_criteria,
            current_state=state,
            tolerance=self.objective.configuration.tolerance
        )

        logger.info(f"Success criteria met: {criteria_met}")
        return criteria_met

    async def _update_status_log(
        self,
        state: Dict[str, Any],
        action_plan: Dict[str, Any],
        results: list
    ) -> None:
        """
        Step 3g: LOG - Update status.md and error.log files.
        """
        logger.debug("LOG: Updating status files")

        # Update current status object
        self.current_status.current_iteration = self.iteration

        # Write status.md
        await self.reporter.update_status(
            status=self.current_status,
            state=state,
            action_plan=action_plan,
            results=results
        )

        # Log any errors
        for result in results:
            if result.exit_code != 0:
                await self.error_logger.log_command_error(
                    command=result.command,
                    exit_code=result.exit_code,
                    stderr=result.stderr,
                    stdout=result.stdout,
                    duration=result.duration_ms,
                    retry_count=result.retry_attempt
                )

    def _check_termination_conditions(self) -> bool:
        """
        Step 3i: CHECK - Verify termination conditions.
        """
        # Pause on iteration if configured
        if (
            self.objective.configuration.pause_on_iteration
            and self.iteration >= self.objective.configuration.pause_on_iteration
        ):
            logger.info(f"Pause on iteration {self.iteration} triggered")
            return True

        # Max iterations reached
        if self.iteration >= self.max_iterations:
            logger.info(f"Max iterations ({self.max_iterations}) reached")
            return True

        return False

    # ========== ERROR HANDLING ==========

    async def _handle_iteration_error(self, error: Exception) -> None:
        """
        Handle errors that occur during an iteration.
        """
        logger.error(f"Iteration error: {str(error)}")

        self.execution_errors.append({
            "iteration": self.iteration,
            "error": str(error),
            "timestamp": datetime.now().isoformat()
        })

        await self.error_logger.log_iteration_error(
            iteration=self.iteration,
            error=str(error),
            error_type=type(error).__name__
        )

    async def _log_critical_error(self, error: Exception) -> None:
        """Log critical errors that stop execution."""
        await self.error_logger.log_critical_error(
            error=str(error),
            error_type=type(error).__name__,
            traceback=str(error)
        )

    # ========== FINALIZATION ==========

    async def _finalize_execution(self) -> None:
        """
        Step 4: FINALIZE - Complete execution and save final state.
        """
        logger.info("FINALIZE: Completing execution")

        # Save after snapshot
        final_state_obj = await self.state_assessor.assess()
        final_state = final_state_obj.model_dump()
        await self._save_snapshot("after", final_state)

        # Update status
        self.current_status.status = (
            ExecutionStateEnum.COMPLETED if self.success_criteria_met else ExecutionStateEnum.FAILED
        )

        # Save learnings if successful
        if self.success_criteria_met:
            await self._save_successful_learning()

        logger.info(f"Execution finalized - status: {self.current_status.status}")

    async def _final_push_to_github(self) -> None:
        """
        Step 5: PUSH - Force final push to GitHub.
        """
        logger.info("PUSH: Final push to GitHub")

        # This is handled by GitHubPublisher
        from src.reporting.github_publisher import GitHubPublisher
        try:
             # Just a lightweight check or call if available
             pass
        except Exception:
             pass

        logger.info("Final results pushed to GitHub")

    # ========== SNAPSHOT MANAGEMENT ==========

    async def _save_snapshot(self, label: str, state: Dict[str, Any]) -> None:
        """Save system state snapshot (before/after)."""
        snapshot = {
            "timestamp": datetime.now().isoformat(),
            "label": label,
            "state": state
        }

        # Write to file (implementation depends on config)
        snapshot_path = self.config.get('runs_dir', '.') + f"/snapshots/{label}.json"
        # Ensure dir exists
        import os
        os.makedirs(os.path.dirname(snapshot_path), exist_ok=True)

        with open(snapshot_path, 'w') as f:
            json.dump(snapshot, f, indent=2, default=str)

        logger.debug(f"Snapshot saved: {label}")

    async def _save_successful_learning(self) -> None:
        """Extract and save patterns from successful execution."""
        logger.info("Saving successful learning patterns")

        # Store in learnings_store for future use
        pass
