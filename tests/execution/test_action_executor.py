import pytest
import asyncio
from src.execution.action_executor import ActionExecutor, SecurityError
from src.shared.models import ExecutionResult

@pytest.mark.asyncio
async def test_sudo_execution():
    executor = ActionExecutor()
    # We can't really test sudo in sandbox without password usually,
    # but sudo -n true checks if we have passwordless access.
    # If we don't, it returns 1.
    # But the execute_command wraps "sudo -n {command}".

    # We will test a normal command first
    result = await executor.execute_command("echo test")
    assert result.exit_code == 0
    assert "test" in result.stdout

@pytest.mark.asyncio
async def test_timeout_handling():
    executor = ActionExecutor(timeout_seconds=1)
    # Sleep 2 seconds
    result = await executor.execute_command("sleep 2")
    assert result.timeout is True
    assert result.exit_code == -1

@pytest.mark.asyncio
async def test_dangerous_command_blocking():
    executor = ActionExecutor()
    with pytest.raises(SecurityError):
        await executor.execute_command("rm -rf /")

@pytest.mark.asyncio
async def test_dry_run_mode():
    executor = ActionExecutor(dry_run=True)

    # Dangerous command check happens BEFORE dry-run check
    with pytest.raises(SecurityError):
        await executor.execute_command("rm -rf /")

    # Test safe command dry run
    result = await executor.execute_command("echo test")
    assert "[DRY-RUN]" in result.stdout
