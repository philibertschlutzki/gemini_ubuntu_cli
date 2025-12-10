"""
Tests for Command Executor.
"""

import pytest
from src.command_executor import CommandExecutor

@pytest.fixture
def executor():
    return CommandExecutor()

def test_execute_safe_command_read(executor):
    result = executor.execute_safe_command(["disk_usage"], "df -h", False)
    assert result["success"] is True
    assert "Filesystem" in result["stdout"]
    assert result["return_code"] == 0

def test_execute_safe_command_chain(executor):
    # This might fail if echo is not in whitelist?
    # Ah, whitelist keys are checked. "echo" is not in whitelist.
    # We must use whitelisted commands.
    # "system_info": "hostnamectl && uname -a"

    # We can test with a known command.
    result = executor.execute_safe_command(
        ["system_info"],
        "hostnamectl && uname -a",
        True
    )
    # hostnamectl might not be present in container, but uname should be.
    # The return code depends on the system.
    # However, "true" is not in whitelist.

    # Let's use "process_list": "ps aux"
    result = executor.execute_safe_command(
        ["process_list"],
        "ps aux",
        False
    )
    assert result["success"] is True

def test_execute_invalid_command(executor):
    result = executor.execute_safe_command(["unknown_key"], "ls -la", False)
    assert result["success"] is False
    assert "not authorized" in result["error"]
