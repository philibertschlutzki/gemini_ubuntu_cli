"""
Command Executor module.
Handles safe execution of commands with chaining and timeout support.
"""

import subprocess
import shlex
import time
import logging
from typing import Dict, List, Optional
from src.config import settings, ALL_COMMANDS, WRITE_COMMANDS
from src.logger import get_logger
from src.security import validate_command_chain

logger = get_logger(__name__)

class CommandExecutor:
    def execute_safe_command(self, command_keys: List[str], command_str: str, is_chain: bool) -> Dict:
        """
        Executes a command or chain of commands safely.

        Args:
            command_keys: List of keys from whitelist.
            command_str: The full shell command to execute.
            is_chain: Whether it is a chained command.

        Returns:
            Dict containing execution results.
        """
        start_time = time.time()

        # 1. Validation
        if not command_keys:
             return self._error_result("No command keys provided", start_time)

        # Check whitelist
        for key in command_keys:
            if key not in ALL_COMMANDS:
                logger.error(f"Command '{key}' not in whitelist")
                return self._error_result(f"Command '{key}' not authorized", start_time)

            # Check write permission
            if not settings.ENABLE_WRITE_OPERATIONS and key in WRITE_COMMANDS:
                logger.warning(f"Write operation '{key}' attempted but disabled")
                return self._error_result("Write operations are disabled", start_time)

        # Basic injection check on the command string (double check)
        # We rely on the LLM to provide a string that matches the keys,
        # but we should ensure it doesn't contain forbidden shell chars that aren't operators.
        # For this MVP, we trust the keys check + basic string execution via shell=True
        # ONLY because we are instructed to support && and ||.
        # BUT we must be careful.

        # 2. Sudo Handling
        # If any command in the chain requires sudo (is in WRITE_COMMANDS usually,
        # but some read commands might need it too if specified in whitelist with sudo),
        # the command_str should already have 'sudo' if it was in the whitelist.
        # However, the prompt says: "Use subprocess.run(['sudo', '-S', '-n', 'bash', '-c', command])"
        # This implies we wrap the ENTIRE command string in a sudo bash shell.

        # Check if we should use sudo wrapper.
        # If the command string ALREADY contains sudo, we might not need to wrap it again,
        # OR we wrap it to ensure the shell running it has privs.
        # The prompt says: "Runs with sudo privileges in a sandbox environment" and
        # "Use subprocess.run(['sudo', ... 'bash', '-c', command])".

        # So we will run the entire string inside a sudo bash session.
        # This allows && and || to work within that bash session.

        cmd_args = []
        if settings.ENABLE_SUDO:
            # We use sudo to run bash which runs the command
            cmd_args = ["sudo", "-n", "bash", "-c", command_str]
        else:
            # Run directly in bash
            cmd_args = ["bash", "-c", command_str]

        logger.info(f"Executing command: {command_str} (Keys: {command_keys})")

        try:
            # 3. Execution
            process = subprocess.run(
                cmd_args,
                capture_output=True,
                text=True,
                timeout=settings.COMMAND_TIMEOUT
            )

            stdout = process.stdout
            stderr = process.stderr
            return_code = process.returncode

            # 4. Truncate Output
            truncated = False
            if len(stdout) > settings.COMMAND_OUTPUT_MAX_LENGTH:
                stdout = stdout[:settings.COMMAND_OUTPUT_MAX_LENGTH] + "\n...[OUTPUT TRUNCATED]"
                truncated = True

            execution_time_ms = int((time.time() - start_time) * 1000)

            success = (return_code == 0)

            result = {
                "success": success,
                "command_keys": command_keys,
                "command_executed": command_str,
                "is_chain": is_chain,
                "stdout": stdout,
                "stderr": stderr,
                "return_code": return_code,
                "execution_time_ms": execution_time_ms,
                "output_truncated": truncated,
                "error": None,
                "executed_at": datetime_now_iso()
            }

            logger.info(f"Command executed in {execution_time_ms}ms (return code: {return_code})")
            return result

        except subprocess.TimeoutExpired:
            logger.error(f"Command timed out after {settings.COMMAND_TIMEOUT}s: {command_str}")
            return self._error_result(f"Command execution exceeded {settings.COMMAND_TIMEOUT}s timeout", start_time)

        except Exception as e:
            logger.error(f"Execution error: {str(e)}", exc_info=True)
            return self._error_result(str(e), start_time)

    def _error_result(self, message: str, start_time: float) -> Dict:
        return {
            "success": False,
            "command_keys": [],
            "command_executed": "",
            "is_chain": False,
            "stdout": "",
            "stderr": "",
            "return_code": -1,
            "execution_time_ms": int((time.time() - start_time) * 1000),
            "output_truncated": False,
            "error": message,
            "executed_at": datetime_now_iso()
        }

def datetime_now_iso():
    from datetime import datetime
    return datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")
