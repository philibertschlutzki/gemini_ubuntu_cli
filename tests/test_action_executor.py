import pytest
import asyncio
from unittest.mock import MagicMock
from src.execution.action_executor import ActionExecutor, SecurityError

class TestActionExecutor:

    @pytest.fixture
    def executor(self):
        return ActionExecutor(timeout_seconds=5)

    @pytest.mark.asyncio
    async def test_execute_safe_command(self, executor):
        result = await executor.execute_command("echo 'hello'")
        assert result.exit_code == 0
        assert "hello" in result.stdout.strip()

    @pytest.mark.asyncio
    async def test_block_dangerous_commands(self, executor):
        dangerous_commands = [
            "rm -rf /",
            "rm -rf /etc",
            ":(){ :|:& };:",
            "mkfs.ext4 /dev/sda",
            "dd if=/dev/zero of=/dev/sda",
            "> /dev/sda"
        ]

        for cmd in dangerous_commands:
            with pytest.raises(SecurityError):
                await executor.execute_command(cmd)

    @pytest.mark.asyncio
    async def test_timeout(self, executor):
        # We assume execute_command uses self.timeout_seconds.
        # But we want to test timeout logic, so we pass a command that sleeps longer than timeout.
        # We need to configure executor with short timeout for this test
        executor.timeout_seconds = 1
        result = await executor.execute_command("sleep 2")
        assert result.exit_code != 0
        assert result.timeout is True
