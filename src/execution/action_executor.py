"""
Action Executor Module.
Executes shell commands with full Sudo/Root access, output capturing, and error classification.
"""

import asyncio
import logging
import time
import os
import re
from enum import Enum
from datetime import datetime
from typing import Tuple, Optional, List, Dict, Union
from src.shared.models import ExecutionResult
from src.execution.retry_handler import RetryHandler, RetryableError, NonRetryableError, MaxRetriesExceeded
# Assuming ErrorLogger is imported or passed in some way.
# Since we are modifying ActionExecutor to use ErrorLogger, we should type hint it
# but to avoid circular import if reporting imports execution, we can use TYPE_CHECKING
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from src.reporting.error_logger import ErrorLogger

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

    def __init__(self,
                 timeout_seconds: int = 300,
                 max_retries: int = 3,
                 dry_run: bool = False,
                 error_logger: Optional['ErrorLogger'] = None):
        self.timeout_seconds = timeout_seconds
        self.max_retries = max_retries
        self.dry_run = dry_run
        self.error_logger = error_logger
        self._sudo_checked = False
        self.current_iteration = 0 # Can be updated by caller

        # Dangerous patterns to block
        self.dangerous_patterns = [
            "rm -rf /", "rm -rf /*", "mkfs", "dd if=/dev/zero",
            ":(){ :|:& };:", "wget http", "curl http", # Block unencrypted downloads if desired, but maybe too strict?
            "> /dev/sda", "> /dev/hda", "mv / /dev/null"
        ]

    async def execute_command(self, command: str, with_sudo: bool = False) -> ExecutionResult:
        """
        Execute shell command with full logging and retry logic.
        """
        # Validierung: Keine gefährlichen Commands
        if self.is_dangerous_command(command):
            logger.error(f"Blocked dangerous command: {command}")
            raise SecurityError(f"Command '{command}' contains dangerous patterns")

        # Build command with sudo if needed
        cmd = f"sudo -n {command}" if with_sudo and not command.strip().startswith("sudo") else command

        # Dry-Run Mode
        if self.dry_run:
            logger.info(f"[DRY-RUN] Would execute: {cmd}")
            return ExecutionResult(
                command=cmd,
                exit_code=0,
                stdout="[DRY-RUN] Command executed successfully",
                stderr="",
                duration_ms=0,
                retry_attempt=0,
                timestamp=datetime.utcnow()
            )

        # Execute with timeout
        try:
            start = time.time()
            process = await asyncio.create_subprocess_shell(
                cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )

            try:
                stdout_data, stderr_data = await asyncio.wait_for(
                    process.communicate(),
                    timeout=self.timeout_seconds
                )

                duration = time.time() - start

                return ExecutionResult(
                    command=cmd,
                    exit_code=process.returncode,
                    stdout=stdout_data.decode(errors='replace'),
                    stderr=stderr_data.decode(errors='replace'),
                    duration_ms=duration * 1000,
                    retry_attempt=0,
                    timestamp=datetime.utcnow(),
                    timeout=False
                )

            except asyncio.TimeoutError:
                try:
                    process.kill()
                    # Wait for process to terminate to avoid zombies
                    await process.wait()
                except ProcessLookupError:
                    pass
                logger.error(f"Command timeout after {self.timeout_seconds}s: {cmd}")

                return ExecutionResult(
                    command=cmd,
                    exit_code=-1,
                    stdout="",
                    stderr="Command timed out",
                    duration_ms=(time.time() - start) * 1000,
                    timeout=True,
                    timestamp=datetime.utcnow()
                )

        except Exception as e:
            logger.error(f"Command execution failed: {str(e)}")
            return ExecutionResult(
                command=cmd,
                exit_code=-1,
                stdout="",
                stderr=str(e),
                duration_ms=0,
                error_message=str(e),
                timestamp=datetime.utcnow()
            )

    async def execute_with_retry(self, action: Union[Dict[str, str], str]) -> ExecutionResult:
        """Execute action mit vollständiger Error-Logging und RetryHandler"""

        # Normalize action to dict if it is a string
        if isinstance(action, str):
            action_dict = {'command': action}
        else:
            action_dict = action

        command = action_dict.get('command', '')

        # Define a single attempt function to be passed to RetryHandler
        async def _attempt_execution() -> ExecutionResult:
            logger.info(f"Executing: {command}")
            result = await self.execute_command(command)

            # 1. Check for unexpected output
            expected_output = action_dict.get('expected_output')
            if expected_output and result.exit_code == 0:
                if not self._matches_expected_output(result.stdout, expected_output):

                    if self.error_logger:
                        self.error_logger.log_unexpected_output(
                            command=command,
                            expected_pattern=expected_output,
                            actual_output=result.stdout,
                            iteration=self.current_iteration
                        )

                    # Raise RetryableError to trigger retry logic
                    raise RetryableError(f"Unexpected output: {result.stdout}")

            # 2. Check for execution failure
            if result.exit_code != 0:
                if self.error_logger:
                    # Note: We don't have 'attempt' count here easily without modifying RetryHandler or tracking it externally.
                    # RetryHandler logs the attempt count.
                    self.error_logger.log_command_error(
                        command=command,
                        exit_code=result.exit_code,
                        stderr=result.stderr,
                        stdout=result.stdout,
                        duration_ms=int(result.duration_ms),
                        iteration=self.current_iteration,
                        retry_attempt=0, # RetryHandler handles counting
                        max_retries=self.max_retries
                    )

                # Raise RetryableError to trigger retry logic
                raise RetryableError(f"Command failed with exit code {result.exit_code}: {result.stderr}")

            return result

        try:
            return await RetryHandler.retry_action(_attempt_execution, max_retries=self.max_retries)

        except MaxRetriesExceeded as e:
            # Handle max retries exceeded
            error_msg = str(e.__cause__) if e.__cause__ else str(e)

            if self.error_logger:
                self.error_logger.log_max_retries_exceeded(
                    command=command,
                    iteration=self.current_iteration,
                    attempts=self.max_retries,
                    last_error=error_msg
                )

            return ExecutionResult(
                command=command,
                exit_code=-1,
                stdout="",
                stderr=error_msg,
                duration_ms=0,
                error_message=f"Max retries exceeded: {error_msg}",
                timestamp=datetime.utcnow()
            )

        except Exception as e:
             # Unexpected error
             return ExecutionResult(
                command=command,
                exit_code=-1,
                stdout="",
                stderr=str(e),
                duration_ms=0,
                error_message=str(e),
                timestamp=datetime.utcnow()
            )

    def _matches_expected_output(self, actual: str, expected: str) -> bool:
        """Check if actual output contains expected pattern (regex or substring)"""
        # Try simple substring first
        if expected in actual:
            return True

        # Try regex
        try:
            if re.search(expected, actual):
                return True
        except re.error:
            pass # Invalid regex, assume it was meant as literal string

        return False

    def is_dangerous_command(self, command: str) -> bool:
        """Checks if command contains dangerous patterns."""
        for pattern in self.dangerous_patterns:
            if pattern in command:
                return True
        return False

    # Alias for compatibility if needed
    async def execute(self, command: str, timeout: Optional[int] = None, max_retries: Optional[int] = None) -> ExecutionResult:
        """
        Execute command with optional override for timeout and retries.
        This wraps execute_with_retry but allows parameter override.
        """
        # If parameters provided, update instance momentarily or just use them
        # However, execute_with_retry uses self.max_retries.
        # A cleaner way is to create a new ActionExecutor or modify logic to accept args.
        # But for now, since execute_with_retry logic is complex, I will update self params if needed
        # OR better, since I am editing the file, I can just update execute_with_retry to accept overrides.

        # But I must be careful not to break existing calls.

        # Let's see: execute_with_retry(self, action: Union[Dict[str, str], str])

        original_max_retries = self.max_retries
        original_timeout = self.timeout_seconds

        if max_retries is not None:
            self.max_retries = max_retries
        if timeout is not None:
            self.timeout_seconds = timeout

        try:
            return await self.execute_with_retry({'command': command})
        finally:
            # Restore defaults
            self.max_retries = original_max_retries
            self.timeout_seconds = original_timeout
