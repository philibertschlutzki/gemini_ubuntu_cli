import asyncio
from typing import List, Dict, Set
from src.shared.models import ObjectiveSpec, ExecutionStateEnum
from src.core.objective_runner import ObjectiveRunner
from src.shared.logger import logger

class ObjectiveScheduler:
    """Manages execution of multiple objectives respecting dependencies."""

    def __init__(self):
        self.objectives: Dict[str, ObjectiveSpec] = {}
        self.completed_ids: Set[str] = set()
        self.failed_ids: Set[str] = set()

    def add_objective(self, spec: ObjectiveSpec):
        self.objectives[spec.id] = spec

    async def run_all(self):
        """Runs all objectives."""
        pending = list(self.objectives.keys())

        while pending:
            progress_made = False

            # Find runnable objectives (dependencies met)
            runnable = []
            for obj_id in pending:
                spec = self.objectives[obj_id]

                # Check dependencies
                deps_met = True
                for dep in spec.dependencies:
                    if dep not in self.completed_ids:
                        deps_met = False
                        break

                if deps_met:
                    runnable.append(obj_id)

            if not runnable:
                if pending:
                    logger.error(f"Deadlock or missing dependencies. Pending: {pending}")
                    break
                else:
                    break

            # Run one by one (or parallel if we enhance this)
            for obj_id in runnable:
                spec = self.objectives[obj_id]
                pending.remove(obj_id)

                logger.info(f"Scheduler: Starting {obj_id}")
                runner = ObjectiveRunner(spec)
                result = await runner.run()

                if result.status == ExecutionStateEnum.COMPLETED:
                    self.completed_ids.add(obj_id)
                    progress_made = True
                else:
                    self.failed_ids.add(obj_id)
                    logger.error(f"Scheduler: Objective {obj_id} failed. Stopping dependent objectives.")
                    # We continue loop, but dependent ones won't become runnable

            if not progress_made and pending:
                # If we ran something but it failed, and we still have pending...
                # Check if pending items depend on failed ones
                # Basically just stop or continue?
                # Spec says "Abbruch" on Gemini error, but for objective failure it might vary.
                # Here if dependencies aren't met, they just sit in pending.
                pass

        logger.info(f"Scheduler finished. Completed: {len(self.completed_ids)}, Failed: {len(self.failed_ids)}")
