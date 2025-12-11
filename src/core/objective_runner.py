import json
import asyncio
from datetime import datetime
from typing import Optional
from src.shared.models import (
    ObjectiveSpec,
    ObjectiveStatus,
    ActionPlan,
    ExecutionStatus,
    ExecutionResult
)
from src.shared.config import settings
from src.shared.logger import logger
from src.ai.gemini_client import GeminiClient
from src.ai.prompt_builder import PromptBuilder
from src.core.state_assessor import StateAssessor
from src.core.context_manager import ContextManager
from src.execution.action_executor import ActionExecutor
from src.execution.criteria_evaluator import CriteriaEvaluator
from src.reporting.markdown_reporter import MarkdownReporter
from src.reporting.error_logger import ErrorLogger
from src.reporting.github_publisher import GitHubPublisher
from src.reporting.dashboard_generator import DashboardGenerator
from src.learning.learnings_store import LearningsStore

class ObjectiveRunner:
    """Main execution loop for an objective."""

    def __init__(self, objective: ObjectiveSpec):
        self.objective = objective
        self.gemini = GeminiClient()
        self.assessor = StateAssessor()
        self.evaluator = CriteriaEvaluator(self.gemini)
        self.context = ContextManager()
        self.learnings_store = LearningsStore()

        # Load learnings
        self.learnings = self.learnings_store.load_learnings()

        # Setup Run Directory
        timestamp = datetime.utcnow().strftime("%Y-%m-%d_%H-%M-%S")
        self.run_id = f"run_{objective.id}_{timestamp}"
        self.run_dir = settings.RUNS_DIRECTORY / self.run_id
        if not self.run_dir.exists():
            self.run_dir.mkdir(parents=True, exist_ok=True)

        self.status = ExecutionStatus(
            objective_id=self.run_id,
            status=ObjectiveStatus.RUNNING,
            active_objective_title=objective.title
        )

        # Reporting
        self.error_logger = ErrorLogger(self.run_dir)
        self.publisher = GitHubPublisher()

    async def _update_reporting(self):
        """Updates status.md, dashboard.md and pushes to GitHub."""
        # 1. Status.md
        status_content = MarkdownReporter.generate_status_report(self.status, self.objective)
        (self.run_dir / "status.md").write_text(status_content, encoding="utf-8")

        # 2. Dashboard
        DashboardGenerator.generate()

        # 3. Publish
        files_to_add = [str(self.run_dir / "status.md"), "dashboard.md"]
        if (self.run_dir / "error.log").exists():
            files_to_add.append(str(self.run_dir / "error.log"))

        await self.publisher.publish_update(
            files_to_add,
            f"Update {self.run_id} Iteration {self.status.current_iteration}"
        )

    async def run(self) -> ExecutionStatus:
        logger.info(f"Starting objective: {self.objective.title} (Run ID: {self.run_id})")

        max_iterations = self.objective.configuration.max_iterations

        try:
            for i in range(1, max_iterations + 1):
                self.status.current_iteration = i
                logger.info(f"Iteration {i}/{max_iterations}")

                # 1. Assess State
                snapshot = await self.assessor.get_system_snapshot()

                # 2. Build Prompt & Generate Plan (with Learnings)
                history = self.context.get_recent_history()
                prompt = PromptBuilder.build_plan_prompt(
                    self.objective,
                    snapshot,
                    i,
                    history,
                    learnings=self.learnings
                )

                plan_response = await self.gemini.generate_content(prompt)

                # 3. Parse Plan
                commands = []
                try:
                    clean_response = plan_response.strip()
                    if clean_response.startswith("```json"):
                        clean_response = clean_response[7:]
                    if clean_response.startswith("```"):
                        clean_response = clean_response[3:]
                    if clean_response.endswith("```"):
                        clean_response = clean_response[:-3]

                    plan_data = json.loads(clean_response)
                    commands = plan_data.get("commands", [])
                    thoughts = plan_data.get("thoughts", "")
                    logger.info(f"Plan thoughts: {thoughts}")

                except json.JSONDecodeError:
                    msg = "Failed to parse plan JSON."
                    logger.error(msg)
                    self.error_logger.log_error(msg, detail=plan_response)
                    self.context.add_entry(f"Iteration {i}: Failed to parse plan.")
                    continue

                # 4. Execute Commands
                for cmd in commands:
                    result = await ActionExecutor.execute(cmd)
                    self.context.add_entry(f"Command: {cmd}\nOutput: {result.stdout}\nError: {result.stderr}\nExit: {result.exit_code}")

                    if result.exit_code != 0:
                        logger.warning(f"Command failed: {cmd}")
                        self.error_logger.log_error(f"Command failed: {cmd}", detail=result.stderr)

                # 5. Evaluate Success
                post_snapshot = await self.assessor.get_system_snapshot()
                success = await self.evaluator.evaluate(self.objective, post_snapshot)

                if success:
                    logger.info("Success criteria met!")
                    self.status.status = ObjectiveStatus.COMPLETED
                    self.status.progress = 100.0

                    # Record Success
                    self.learnings_store.record_success({
                        "objective": self.objective.title,
                        "iterations": i,
                        "timestamp": datetime.utcnow().isoformat()
                    })

                    await self._update_reporting()
                    return self.status

                await self._update_reporting()

            logger.warning("Max iterations reached without success.")
            self.status.status = ObjectiveStatus.FAILED

            # Record Failure
            self.learnings_store.record_failure({
                "objective": self.objective.title,
                "reason": "Max iterations reached",
                "timestamp": datetime.utcnow().isoformat()
            })

            await self._update_reporting()
            return self.status

        except Exception as e:
            logger.exception(f"Unhandled exception in runner: {e}")
            self.status.status = ObjectiveStatus.FAILED
            self.error_logger.log_error("Critical Runner Exception", detail=str(e))
            await self._update_reporting()
            raise e
