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
from typing import Tuple, Optional, List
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

    def __init__(self, timeout_seconds: int = 300, max_retries: int = 3, dry_run: bool = False):
        self.timeout_seconds = timeout_seconds
        self.max_retries = max_retries
        self.dry_run = dry_run
        self._sudo_checked = False

        # Dangerous patterns to block
        self.dangerous_patterns = [
            "rm -rf /", "rm -rf /*", "mkfs", "dd if=/dev/zero"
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

                # According to the prompt, we should return ExecutionResult with timeout=True
                # instead of raising exception, or handle it in ObjectiveRunner.
                # The prompt for Tag 4: AUFGABE 1 says: "return ExecutionResult(timeout=True)"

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
            # For other unexpected errors, we might still raise or return failed result.
            # I'll return a failed result to keep the flow consistent.
            return ExecutionResult(
                command=cmd,
                exit_code=-1,
                stdout="",
                stderr=str(e),
                duration_ms=0,
                error_message=str(e),
                timestamp=datetime.utcnow()
            )

    def is_dangerous_command(self, command: str) -> bool:
        """Checks if command contains dangerous patterns."""
        for pattern in self.dangerous_patterns:
            if pattern in command:
                return True
        return False

    # Alias for compatibility if needed, but execute_command is the prompt name
    execute = execute_command
