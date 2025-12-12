import pytest
import asyncio
from unittest.mock import AsyncMock, patch, MagicMock
from datetime import datetime
from pathlib import Path

from src.core.objective_runner import ObjectiveRunner
from src.shared.models import ObjectiveSpec, ObjectiveConfig, SuccessCriterion
from src.shared.exceptions import ActionParsingError

# Mock objects
@pytest.fixture
def mock_objective():
    return ObjectiveSpec(
        title="Test Objective",
        primary_goal="Do something",
        success_criteria=[
            SuccessCriterion(
                name="Test Criteria",
                target_value=1,
                operator="==",
                measurement_command="echo 1"
            )
        ],
        configuration=ObjectiveConfig(
            max_iterations=5,
            command_timeout=10,
            max_tokens=1000
        )
    )

@pytest.fixture
def mock_settings():
    settings = MagicMock()
    settings.RUNS_DIRECTORY = "/tmp/runs"
    settings.BASE_DIR = "/tmp/base"
    settings.GITHUB_TOKEN = "token"
    settings.GITHUB_BRANCH = "main"
    settings.GEMINI_API_KEY = "key"
    return settings

@pytest.mark.asyncio
async def test_assess_returns_system_state(mock_objective, mock_settings):
    """Test that assess() collects system metrics"""
    with patch("src.core.objective_runner.psutil") as mock_psutil:
        mock_psutil.cpu_percent.return_value = 10.0
        mock_psutil.cpu_count.return_value = 4
        mock_psutil.virtual_memory().percent = 50.0
        mock_psutil.virtual_memory().available = 1024 * 1024 * 100
        mock_psutil.virtual_memory().used = 1024 * 1024 * 100
        mock_psutil.disk_usage('/').percent = 30.0
        mock_psutil.disk_usage('/').free = 1024 * 1024 * 1024 * 10
        mock_psutil.disk_usage('/').used = 1024 * 1024 * 1024 * 10
        mock_psutil.net_io_counters().bytes_sent = 1000
        mock_psutil.net_io_counters().bytes_recv = 2000
        mock_psutil.process_iter.return_value = []

        runner = ObjectiveRunner(mock_objective, mock_settings, "test_run")
        # Mock _check_service_status since it calls systemctl
        runner._check_service_status = AsyncMock(return_value={})

        state = await runner.assess()

        assert state.cpu_percent == 10.0
        assert state.memory_percent == 50.0
        assert state.disk_percent == 30.0

@pytest.mark.asyncio
async def test_snapshot_creation_and_comparison(mock_objective, mock_settings, tmp_path):
    """Test snapshot functionality"""
    mock_settings.RUNS_DIRECTORY = str(tmp_path)
    runner = ObjectiveRunner(mock_objective, mock_settings, "test_run")

    # Mock assess to return consistent values
    with patch.object(runner, 'assess') as mock_assess:
        mock_state = MagicMock()
        mock_state.cpu_percent = 10.0
        mock_state.memory_percent = 20.0
        mock_state.memory_used_mb = 100.0
        mock_state.disk_percent = 30.0
        mock_state.disk_used_gb = 10.0
        mock_state.network_bytes_sent = 1000
        mock_state.network_bytes_recv = 1000
        mock_state.processes = []
        mock_state.services = {}
        mock_assess.return_value = mock_state

        await runner.take_snapshot("before")

        mock_state.cpu_percent = 20.0 # Changed
        mock_state.memory_percent = 25.0 # Changed
        await runner.take_snapshot("after")

        comparison = await runner.compare_snapshots("before", "after")
        assert comparison["cpu_change"] == 10.0
        assert comparison["memory_change"] == 5.0

@pytest.mark.asyncio
async def test_build_gemini_context(mock_objective, mock_settings):
    """Test context building for Gemini"""
    runner = ObjectiveRunner(mock_objective, mock_settings, "test_run")

    with patch.object(runner, 'assess') as mock_assess, \
         patch.object(runner.learnings_store, 'get_relevant_patterns') as mock_learnings:

        mock_state = MagicMock()
        mock_state.cpu_percent = 10.0
        # Fix: Provide float values for fields used in formatting
        mock_state.memory_percent = 20.0
        mock_state.memory_used_mb = 100.0
        mock_state.disk_percent = 30.0
        mock_state.disk_used_gb = 10.0
        mock_state.processes = []
        mock_state.services = {}

        mock_assess.return_value = mock_state
        mock_learnings.return_value = {}

        context = await runner.build_gemini_context(1)

        assert "Objective" in context
        # assert "Success Criteria" in context # Removed as new build_full_context is simpler
        assert "System State" in context

@pytest.mark.asyncio
async def test_parse_action_plan(mock_objective, mock_settings):
    """Test parsing Gemini response into action"""
    runner = ObjectiveRunner(mock_objective, mock_settings, "test_run")
    runner.action_executor.execute = AsyncMock()
    runner.action_executor.execute.return_value = MagicMock(exit_code=0, stdout="ok", stderr="", duration_ms=100, retry_attempt=0)

    gemini_response = '''
    {"next_action": "echo hello", "explanation": "test"}
    '''

    result = await runner.parse_and_execute_action(gemini_response, 1)
    assert result['action'] == "echo hello"
    assert result['success'] is True

@pytest.mark.asyncio
async def test_parse_action_plan_fail(mock_objective, mock_settings):
    """Test parsing invalid JSON"""
    runner = ObjectiveRunner(mock_objective, mock_settings, "test_run")

    gemini_response = "Not JSON"

    with pytest.raises(ActionParsingError):
        await runner.parse_and_execute_action(gemini_response, 1)

@pytest.mark.asyncio
async def test_evaluate_success(mock_objective, mock_settings):
    """Test evaluate_success"""
    runner = ObjectiveRunner(mock_objective, mock_settings, "test_run")
    runner.assess = AsyncMock()
    mock_state = MagicMock()
    mock_state.cpu_percent = 10.0
    mock_state.memory_percent = 10.0
    mock_state.disk_percent = 10.0
    runner.assess.return_value = mock_state

    runner.gemini_client.call_gemini = AsyncMock(return_value='{"criteria_met": true}')

    success = await runner.evaluate_success(1)
    assert success is True

@pytest.mark.asyncio
async def test_run_loop(mock_objective, mock_settings, tmp_path):
    """Test the main run loop"""
    mock_settings.RUNS_DIRECTORY = str(tmp_path)
    runner = ObjectiveRunner(mock_objective, mock_settings, "test_run")

    # Mock all external calls
    runner.assess = AsyncMock()
    runner.assess.return_value = MagicMock(
        cpu_percent=10.0,
        memory_percent=10.0,
        disk_percent=10.0,
        memory_used_mb=100.0,
        disk_used_gb=10.0,
        network_bytes_sent=0,
        network_bytes_recv=0,
        processes=[],
        services={}
    )
    runner.build_gemini_context = AsyncMock(return_value="context")
    runner.gemini_client.call_gemini = AsyncMock(return_value='{"next_action": "ls"}')
    runner.gemini_client.tokens_used = 100 # Mock token usage
    runner.parse_and_execute_action = AsyncMock(return_value={"action": "ls", "success": True})
    runner.evaluate_success = AsyncMock(side_effect=[False, True]) # Succeed on second iteration
    runner.update_status_md = AsyncMock()
    runner.extract_and_store_learnings = AsyncMock()
    runner.take_snapshot = AsyncMock()
    runner.compare_snapshots = AsyncMock(return_value={})
    runner.github_publisher.initialize_run_structure = MagicMock()
    runner.github_publisher.auto_push_loop = AsyncMock()

    result = await runner.run()

    assert result['success'] is True
    assert result['iterations'] == 2
