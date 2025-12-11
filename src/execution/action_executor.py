"""
Action Executor Module.
Executes shell commands with optional sudo access and retry logic.
"""

import asyncio
import logging
import time
from datetime import datetime
from src.shared.models import ExecutionResult

logger = logging.getLogger(__name__)

class ActionExecutor:
    """Executes shell commands."""

    def __init__(self, timeout_seconds: int = 300, max_retries: int = 3):
        self.timeout_seconds = timeout_seconds
        self.max_retries = max_retries

    async def execute(self, command: str, with_sudo: bool = False) -> ExecutionResult:
        """
        Execute a command in the shell with retry logic.

        Args:
            command: The command string to execute.
            with_sudo: Whether to prepend 'sudo'.

        Returns:
            ExecutionResult object.
        """
        last_result = None

        for attempt in range(1, self.max_retries + 1):
            last_result = await self._execute_single(command, with_sudo, attempt)

            if last_result.exit_code == 0:
                return last_result

            # If failed, log and wait before retry (exponential backoff)
            if attempt < self.max_retries:
                wait_time = 2 ** (attempt - 1)
                logger.warning(f"Command failed (Exit {last_result.exit_code}). Retrying in {wait_time}s...")
                await asyncio.sleep(wait_time)

        return last_result

    async def _execute_single(self, command: str, with_sudo: bool, attempt: int) -> ExecutionResult:
        final_cmd = command
        if with_sudo and not command.strip().startswith("sudo"):
            final_cmd = f"sudo {command}"

        start_time = time.time()

        try:
            logger.debug(f"Executing (Attempt {attempt}): {final_cmd}")
            process = await asyncio.create_subprocess_shell(
                final_cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                limit=1024*1024
            )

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
                duration = (time.time() - start_time) * 1000
                return ExecutionResult(
                    command=final_cmd,
                    exit_code=-1,
                    stdout="",
                    stderr=f"Command timed out after {self.timeout_seconds}s",
                    duration_ms=duration,
                    retry_attempt=attempt
                )

            duration = (time.time() - start_time) * 1000

            stdout_str = stdout_data.decode(errors='replace')
            stderr_str = stderr_data.decode(errors='replace')

            return ExecutionResult(
                command=final_cmd,
                exit_code=process.returncode,
                stdout=stdout_str,
                stderr=stderr_str,
                duration_ms=duration,
                retry_attempt=attempt
            )

        except Exception as e:
            duration = (time.time() - start_time) * 1000
            logger.error(f"Execution failed: {e}")
            return ExecutionResult(
                command=final_cmd,
                exit_code=-1,
                stdout="",
                stderr=str(e),
                duration_ms=duration,
                retry_attempt=attempt
            )

    async def execute_all(self, commands: list[str]) -> list[ExecutionResult]:
        """Execute a list of commands sequentially."""
        results = []
        for cmd in commands:
            result = await self.execute(cmd)
            results.append(result)
            if result.exit_code != 0:
                # Stop on failure for safety in this basic runner
                break
        return results
