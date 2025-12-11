"""
Action Executor Module.
Executes shell commands with full Sudo/Root access, output capturing, and error classification.
"""

import asyncio
import logging
import time
import os
from enum import Enum
from datetime import datetime
from typing import Tuple, Optional
from src.shared.models import ExecutionResult

logger = logging.getLogger(__name__)

class ErrorType(Enum):
    TRANSIENT = "transient"
    PERMANENT = "permanent"
    UNCERTAIN = "uncertain"

class SecurityError(Exception):
    pass

class CommandTimeoutError(Exception):
    def __init__(self, command, timeout):
        super().__init__(f"Command '{command}' timed out after {timeout}s")
        self.command = command
        self.timeout = timeout

class CommandExecutionError(Exception):
    def __init__(self, command, message):
        super().__init__(f"Command '{command}' failed: {message}")
        self.command = command

class ActionExecutor:
    """Executes shell commands with advanced handling."""

    def __init__(self, timeout_seconds: int = 300, max_retries: int = 3):
        self.timeout_seconds = timeout_seconds
        self.max_retries = max_retries
        self._sudo_checked = False

    async def execute(self, command: str, with_sudo: bool = False) -> ExecutionResult:
        """
        Execute shell command with full logging and retry logic.
        """
        # Validate sudo access if needed
        if with_sudo and not self._sudo_checked:
            if not await self.check_sudo_access():
                raise SecurityError("No passwordless sudo access")
            self._sudo_checked = True

        # Build command with sudo if needed
        cmd = f"sudo {command}" if with_sudo and not command.strip().startswith("sudo") else command

        # Retry loop handled here or by caller?
        # The prompt for Module 2 says "return Error Classification for retry_handler",
        # but also "Retry Logic - max 3 times" in objective_runner.
        # The pseudocode for Module 2 shows `execute` calling `asyncio.create_subprocess_shell` directly
        # and raising Exceptions. The retry logic is in `objective_runner.py` (which catches CommandExecutionError).
        # However, the `execute` method signature in the prompt returns `ActionResult` (ExecutionResult).

        # I will implement `execute` as a single execution attempt that raises specific exceptions
        # so `objective_runner` can retry, OR handle retries internally if that's preferred.
        # But looking at `objective_runner` implementation I just did, it catches `CommandExecutionError`
        # and does its own retry.
        # WAIT, `objective_runner` I implemented calls `execute` and expects `ExecutionResult`.
        # It handles retries IF it catches an Exception? No, it checks `result.exit_code`.
        # Actually my `objective_runner` implementation:
        # result = await self.action_executor.execute(...)
        # if result.exit_code != 0 ...

        # So `execute` should probably return ExecutionResult even on failure, unless it's a catastrophic error.
        # BUT the prompt for Module 2 `execute` pseudocode RAISES `CommandTimeoutError` and `CommandExecutionError`.
        # If I raise exceptions, `objective_runner` needs to catch them.
        # My `objective_runner` has:
        # except Exception as e: ... log_critical_error ...
        # It does NOT have a specific retry loop inside `execute_iteration` for *individual* commands,
        # it has a retry loop for the *whole iteration* if `CommandExecutionError` is raised.

        # So if `execute` raises `CommandExecutionError`, the *whole iteration* is retried.
        # If `execute` returns a failed `ExecutionResult`, the iteration continues but logs failure.

        # The prompt for Module 2 says: "Transient (kann wiederholt werden)... Return Error Classification for retry_handler".
        # This implies `execute` should probably encapsulate the retry logic for transient errors OR return info for the caller.
        # Given `objective_runner` step 3.e loop:
        # for action in actions: result = await ...execute...

        # I will implement `execute` to attempt execution and return `ExecutionResult`.
        # If it fails with a *system* error (timeout, etc), it might raise.
        # But `objective_runner` expects `ExecutionResult`.

        # Let's look at Module 2 pseudocode again.
        # It returns `ActionResult`.
        # It RAISES `CommandTimeoutError` inside `execute`.
        # It RAISES `CommandExecutionError` inside `execute`.

        # If I raise, my `objective_runner` will catch it in the `except Exception` block
        # and trigger the *iteration* retry. This matches the plan.

        try:
            start = time.time()
            process = await asyncio.create_subprocess_shell(
                cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                limit=1024*1024*100 # 100MB limit
            )

            # Execute with timeout
            try:
                stdout_data, stderr_data = await asyncio.wait_for(
                    process.communicate(),
                    timeout=self.timeout_seconds
                )
            except asyncio.TimeoutError:
                try:
                    process.kill()
                except ProcessLookupError:
                    pass
                logger.error(f"Command timeout after {self.timeout_seconds}s: {cmd}")
                raise CommandTimeoutError(cmd, self.timeout_seconds)

            duration = time.time() - start
            exit_code = process.returncode

            # Build result
            result = ExecutionResult(
                command=cmd,
                exit_code=exit_code,
                stdout=stdout_data.decode(errors='replace'),
                stderr=stderr_data.decode(errors='replace'),
                duration_ms=duration * 1000,
                success=exit_code == 0,
                executed_at=datetime.now()
            )

            logger.info(f"Command executed: {cmd} (exit {exit_code}, {duration:.2f}s)")

            return result

        except CommandTimeoutError:
            raise
        except Exception as e:
            logger.error(f"Command execution failed: {str(e)}")
            raise CommandExecutionError(cmd, str(e))

    async def check_sudo_access(self) -> bool:
        """Check if passwordless sudo is available."""
        try:
            proc = await asyncio.create_subprocess_shell(
                "sudo -n true",
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            await proc.communicate()
            return proc.returncode == 0
        except Exception:
            return False

    def classify_error(self, error: Exception) -> ErrorType:
        """Classify if error should be retried."""
        error_str = str(error).lower()

        # Transient errors (retry)
        transient = [
            'timeout', 'connection refused', 'temporarily unavailable',
            'try again', 'resource busy'
        ]
        if any(pattern in error_str for pattern in transient):
            return ErrorType.TRANSIENT

        # Permanent errors (don't retry)
        permanent = [
            'command not found', 'permission denied', 'no such file',
            'syntax error'
        ]
        if any(pattern in error_str for pattern in permanent):
            return ErrorType.PERMANENT

        # Default: uncertain, try once
        return ErrorType.UNCERTAIN

    async def execute_all(self, commands: list[str]) -> list[ExecutionResult]:
        """Execute a list of commands sequentially."""
        results = []
        for cmd in commands:
            # We don't know if sudo is needed here, assuming False or parsed from cmd
            requires_sudo = cmd.strip().startswith("sudo")
            cmd_clean = cmd.replace("sudo ", "") if requires_sudo else cmd

            # But execute handles the prepend.
            # If input is "sudo ls", execute("sudo ls", False) -> "sudo ls".
            # execute("ls", True) -> "sudo ls".
            # Safe to pass full string with False if it already has sudo.

            try:
                result = await self.execute(cmd, with_sudo=False)
                results.append(result)
            except Exception as e:
                # If exception raised (timeout/execution error), we construct a failed result for the list
                # or break.
                # Since execute_all is usually for batch scripts, stopping is safer.
                logger.error(f"Batch execution stopped due to error: {e}")
                break

        return results
