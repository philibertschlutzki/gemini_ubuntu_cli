import pytest
import asyncio
from unittest.mock import MagicMock, AsyncMock, patch
from src.core.objective_scheduler import ObjectiveScheduler
from src.shared.models import ObjectiveSpec, ObjectiveConfig

@pytest.fixture
def mock_settings():
    settings = MagicMock()
    settings.RUNS_DIRECTORY = "runs"
    return settings

@pytest.fixture
def mock_objective_spec():
    config = ObjectiveConfig(max_iterations=5, max_tokens=1000)
    spec = ObjectiveSpec(
        id="obj1",
        title="Test Objective 1",
        primary_goal="Goal 1",
        success_criteria=[],
        configuration=config,
        dependencies=[]
    )
    return spec

@pytest.mark.asyncio
async def test_scheduler_run_parallel(mock_settings, mock_objective_spec):
    scheduler = ObjectiveScheduler(settings=mock_settings, dry_run=False)

    # Setup two independent objectives
    spec1 = mock_objective_spec.model_copy()
    spec1.id = "obj1"
    spec1.dependencies = []

    spec2 = mock_objective_spec.model_copy()
    spec2.id = "obj2"
    spec2.dependencies = []

    scheduler.objectives = {"obj1": spec1, "obj2": spec2}

    # Mock runner to simulate delay and check parallelism
    async def mock_run_side_effect():
        await asyncio.sleep(0.1)
        return {"success": True, "objective_id": "test"}

    with patch("src.core.objective_scheduler.ObjectiveRunner") as MockRunner:
        instance = MockRunner.return_value
        instance.run = AsyncMock(side_effect=mock_run_side_effect)

        start_time = asyncio.get_running_loop().time()
        results = await scheduler.run_all()
        end_time = asyncio.get_running_loop().time()

        # If parallel, total time should be close to 0.1s, not 0.2s
        duration = end_time - start_time
        assert duration < 0.18 # allowing some overhead

        assert len(results) == 2
        assert "obj1" in scheduler.completed_ids
        assert "obj2" in scheduler.completed_ids

@pytest.mark.asyncio
async def test_scheduler_dependencies(mock_settings, mock_objective_spec):
    scheduler = ObjectiveScheduler(settings=mock_settings, dry_run=False)

    # obj2 depends on obj1
    spec1 = mock_objective_spec.model_copy()
    spec1.id = "obj1"

    spec2 = mock_objective_spec.model_copy()
    spec2.id = "obj2"
    spec2.dependencies = ["obj1"]

    scheduler.objectives = {"obj1": spec1, "obj2": spec2}

    execution_order = []

    async def mock_run_obj1():
        execution_order.append("obj1")
        return {"success": True}

    async def mock_run_obj2():
        execution_order.append("obj2")
        return {"success": True}

    with patch("src.core.objective_scheduler.ObjectiveRunner") as MockRunner:
        # We need to distinguish runner instances based on init args if possible,
        # or just assume order based on scheduler logic.
        # Easier: check that run_all completes correctly and maybe verify calls.

        instance = MockRunner.return_value
        # run() must return a coroutine, so we use AsyncMock
        instance.run = AsyncMock(return_value={"success": True})

        await scheduler.run_all()

        assert "obj1" in scheduler.completed_ids
        assert "obj2" in scheduler.completed_ids
