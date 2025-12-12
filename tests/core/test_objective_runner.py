import pytest
import asyncio
from unittest.mock import MagicMock, AsyncMock
from src.core.objective_runner import ObjectiveRunner, IterationResult
from src.shared.models import ObjectiveSpec, ObjectiveConfig, SuccessCriterion

@pytest.fixture
def mock_dependencies():
    return {
        "gemini_client": AsyncMock(),
        "context_manager": MagicMock(),
        "state_assessor": AsyncMock(),
        "action_executor": AsyncMock(),
        "criteria_evaluator": AsyncMock(),
        "reporter": AsyncMock(),
        "error_logger": MagicMock(),
        "github_publisher": MagicMock()
    }

@pytest.fixture
def objective_spec():
    return ObjectiveSpec(
        title="Test Objective",
        primary_goal="Test Goal",
        success_criteria=[SuccessCriterion(name="Test", target_value=1, operator="==", unit="x")],
        configuration=ObjectiveConfig(max_iterations=5, pause_after_error=False)
    )

@pytest.mark.asyncio
async def test_full_iteration(mock_dependencies, objective_spec):
    # Setup runner with mocks
    runner = ObjectiveRunner(objective_spec, {}, "run-123")

    # Inject mocks
    runner.gemini_client = mock_dependencies["gemini_client"]
    runner.state_assessor = mock_dependencies["state_assessor"]
    runner.context_manager = mock_dependencies["context_manager"]
    runner.action_executor = mock_dependencies["action_executor"]
    runner.criteria_evaluator = mock_dependencies["criteria_evaluator"]
    runner.reporter = mock_dependencies["reporter"]
    runner.github_publisher = mock_dependencies["github_publisher"]

    # Configure mock returns
    mock_dependencies["state_assessor"].get_system_state.return_value = MagicMock(model_dump=lambda: {})
    mock_dependencies["gemini_client"].call_gemini.return_value = "Mock Response"
    mock_dependencies["gemini_client"].parse_action_plan.return_value = {"actions": [{"command": "echo test"}]}

    # Fix: AsyncMock execution
    mock_dependencies["action_executor"].execute_command.return_value = MagicMock()
    mock_dependencies["criteria_evaluator"].check_success.return_value = False # Not yet successful

    result = await runner.execute_iteration(1)

    assert result == IterationResult.CONTINUE
    mock_dependencies["gemini_client"].call_gemini.assert_called_once()

    # Verify criteria evaluator was called
    mock_dependencies["criteria_evaluator"].check_success.assert_called()

@pytest.mark.asyncio
async def test_success_detection(mock_dependencies, objective_spec):
    runner = ObjectiveRunner(objective_spec, {}, "run-123")
    runner.gemini_client = mock_dependencies["gemini_client"]
    runner.state_assessor = mock_dependencies["state_assessor"]
    runner.context_manager = mock_dependencies["context_manager"]
    runner.action_executor = mock_dependencies["action_executor"]
    runner.criteria_evaluator = mock_dependencies["criteria_evaluator"]
    runner.reporter = mock_dependencies["reporter"]
    runner.github_publisher = mock_dependencies["github_publisher"]

    mock_dependencies["state_assessor"].get_system_state.return_value = MagicMock(model_dump=lambda: {})
    mock_dependencies["gemini_client"].call_gemini.return_value = "Plan"
    mock_dependencies["gemini_client"].parse_action_plan.return_value = {"actions": []}
    mock_dependencies["criteria_evaluator"].check_success.return_value = True # Success!

    result = await runner.execute_iteration(1)
    assert result == IterationResult.SUCCESS

@pytest.mark.asyncio
async def test_termination_on_max_iterations(mock_dependencies, objective_spec):
    objective_spec.configuration.max_iterations = 1
    runner = ObjectiveRunner(objective_spec, {}, "run-123")
    runner.gemini_client = mock_dependencies["gemini_client"]
    runner.state_assessor = mock_dependencies["state_assessor"]
    runner.context_manager = mock_dependencies["context_manager"]
    runner.action_executor = mock_dependencies["action_executor"]
    runner.criteria_evaluator = mock_dependencies["criteria_evaluator"]
    runner.reporter = mock_dependencies["reporter"]
    runner.github_publisher = mock_dependencies["github_publisher"]

    mock_dependencies["state_assessor"].get_system_state.return_value = MagicMock(model_dump=lambda: {})
    mock_dependencies["gemini_client"].call_gemini.return_value = "Plan"
    mock_dependencies["gemini_client"].parse_action_plan.return_value = {"actions": []}
    mock_dependencies["criteria_evaluator"].check_success.return_value = False

    result = await runner.execute_iteration(1)
    assert result == IterationResult.MAX_ITERATIONS_REACHED

@pytest.mark.asyncio
async def test_pause_resume(mock_dependencies, objective_spec):
    runner = ObjectiveRunner(objective_spec, {}, "run-123")
    runner.paused = True

    # We set a shorter sleep in wait_for_resume to speed up test or mock it
    # We can patch asyncio.sleep but it's used by wait_for_resume too.

    async def resume_soon():
        # Wait a bit then unpause
        await asyncio.sleep(0.1)
        runner.paused = False

    task = asyncio.create_task(runner.wait_for_resume())
    asyncio.create_task(resume_soon())

    # The runner waits for resume.
    # The resume_soon task will unpause it.

    await asyncio.wait_for(task, timeout=2.0)
    assert not runner.paused
