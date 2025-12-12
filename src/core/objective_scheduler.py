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
        running_tasks = {} # map id -> task

        while pending or running_tasks:
            # 1. Identify runnable objectives
            runnable = []
            for obj_id in pending:
                spec = self.objectives[obj_id]
                # Check dependencies
                if all(dep in self.completed_ids for dep in spec.dependencies):
                    runnable.append(obj_id)

            # 2. Check for deadlocks if nothing is running and nothing is runnable
            if not runnable and not running_tasks and pending:
                logger.error(
                    f"Deadlock or circular dependency detected. Pending: {pending}")
                for obj_id in pending:
                    self.failed_ids.add(obj_id)
                break

            # 3. Start runnable objectives
            for obj_id in runnable:
                pending.remove(obj_id)
                spec = self.objectives[obj_id]

                logger.info(f"Scheduler: Starting objective '{spec.title}' in background")
                run_id = f"run_{spec.id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

                runner = ObjectiveRunner(
                    objective_spec=spec, settings=self.settings, run_id=run_id, dry_run=self.dry_run)

                # Create task
                task = asyncio.create_task(runner.run())
                running_tasks[obj_id] = task

            # 4. Wait for at least one task to complete if we have running tasks
            if running_tasks:
                done, pending_tasks = await asyncio.wait(
                    running_tasks.values(),
                    return_when=asyncio.FIRST_COMPLETED
                )

                # Process completed tasks
                for task in done:
                    # Find which obj_id this task belongs to
                    completed_obj_id = None
                    for oid, t in running_tasks.items():
                        if t == task:
                            completed_obj_id = oid
                            break

                    if completed_obj_id:
                        del running_tasks[completed_obj_id]
                        try:
                            result = await task
                            execution_results.append(result)

                            # result is a dict according to ObjectiveRunner.run() return type annotation
                            success = result.get('success', False) if isinstance(result, dict) else getattr(result, 'success', False)

                            if success:
                                self.completed_ids.add(completed_obj_id)
                                logger.info(
                                    f"Scheduler: Objective '{self.objectives[completed_obj_id].title}' completed successfully.")
                            else:
                                self.failed_ids.add(completed_obj_id)
                                logger.error(
                                    f"Scheduler: Objective '{self.objectives[completed_obj_id].title}' failed.")
                        except Exception as e:
                            logger.error(f"Scheduler: Objective '{self.objectives[completed_obj_id].title}' raised exception: {e}")
                            self.failed_ids.add(completed_obj_id)
            else:
                 # Should theoretically not happen due to deadlock check, but safety break
                 if pending:
                     logger.warning("Scheduler loop empty but pending items remain.")
                     break

        logger.info(
            f"Scheduler finished. Completed: {len(self.completed_ids)}, Failed: {len(self.failed_ids)}")
        return execution_results
