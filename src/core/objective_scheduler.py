import asyncio
from typing import List, Dict, Set
from pathlib import Path
from datetime import datetime
from src.shared.models import ObjectiveSpec, ExecutionStateEnum
from src.core.objective_runner import ObjectiveRunner
from src.core.objective_parser import ObjectiveParser
from src.shared.logger import logger
from src.shared.config import Settings


class ObjectiveScheduler:
    """Manages execution of multiple objectives respecting dependencies."""

    def __init__(self, settings: Settings, dry_run: bool = False):
        self.objectives: Dict[str, ObjectiveSpec] = {}
        self.completed_ids: Set[str] = set()
        self.failed_ids: Set[str] = set()
        self.settings = settings
        self.parser = ObjectiveParser()
        self.dry_run = dry_run

    def add_objective(self, objective_path: Path):
        spec = self.parser.parse(objective_path)
        if not spec.id:
            spec.id = objective_path.stem
        self.objectives[spec.id] = spec

    async def run_all(self):
        """Runs all objectives."""
        if self.dry_run:
            logger.info("Scheduler dry run: All objectives will be parsed but not executed.")
            # In a dry run, we can just return a success message for each objective
            return [{"success": True, "reason": "Dry run"} for _ in self.objectives]

        execution_results = []
        pending = list(self.objectives.keys())

        while pending:
            progress_made = False
            runnable = []
            for obj_id in pending:
                spec = self.objectives[obj_id]

                if all(dep in self.completed_ids for dep in spec.dependencies):
                    runnable.append(obj_id)

            if not runnable and pending:
                logger.error(
                    f"Deadlock or circular dependency detected. Pending: {pending}")
                for obj_id in pending:
                    self.failed_ids.add(obj_id)
                break

            for obj_id in runnable:
                spec = self.objectives[obj_id]
                pending.remove(obj_id)
                progress_made = True

                logger.info(f"Scheduler: Starting objective '{spec.title}'")
                run_id = f"run_{spec.id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
                runner = ObjectiveRunner(
                    objective_spec=spec, settings=self.settings, run_id=run_id, dry_run=self.dry_run)
                result = await runner.run()
                execution_results.append(result)

                if result.get('success', False):
                    self.completed_ids.add(obj_id)
                    logger.info(
                        f"Scheduler: Objective '{spec.title}' completed successfully.")
                else:
                    self.failed_ids.add(obj_id)
                    logger.error(
                        f"Scheduler: Objective '{spec.title}' failed.")

            if not progress_made and pending:
                logger.warning(
                    "No progress made in this iteration, but objectives are still pending. This should not happen.")
                break

        logger.info(
            f"Scheduler finished. Completed: {len(self.completed_ids)}, Failed: {len(self.failed_ids)}")
        return execution_results
