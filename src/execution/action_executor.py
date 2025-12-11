import asyncio
import time
import shlex
from typing import Optional
from src.shared.models import ExecutionResult
from src.shared.config import settings
from src.shared.logger import logger

class ActionExecutor:
    """Executes shell commands with timeout and capture."""

    @staticmethod
    async def execute(command: str, timeout: Optional[int] = None, retry_attempt: int = 0) -> ExecutionResult:
        if timeout is None:
            timeout = settings.COMMAND_TIMEOUT if hasattr(settings, 'COMMAND_TIMEOUT') else 300

        start_time = time.time()
        logger.debug(f"Executing command: {command} (Attempt: {retry_attempt})")

        try:
            process = await asyncio.create_subprocess_shell(
                command,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )

            try:
                stdout_bytes, stderr_bytes = await asyncio.wait_for(process.communicate(), timeout=timeout)
                stdout = stdout_bytes.decode('utf-8', errors='replace')
                stderr = stderr_bytes.decode('utf-8', errors='replace')
                exit_code = process.returncode
            except asyncio.TimeoutError:
                # Kill the process if it times out
                try:
                    process.kill()
                    await process.wait()
                except ProcessLookupError:
                    pass

                stdout = ""
                stderr = f"Command timed out after {timeout} seconds"
                exit_code = 124 # Standard timeout exit code

        except Exception as e:
            stdout = ""
            stderr = f"Execution failed: {str(e)}"
            exit_code = -1

        duration = (time.time() - start_time) * 1000 # ms

        result = ExecutionResult(
            command=command,
            exit_code=exit_code,
            stdout=stdout,
            stderr=stderr,
            duration_ms=duration,
            retry_attempt=retry_attempt
        )

        if exit_code != 0:
            logger.warning(f"Command failed: {command} (Exit: {exit_code})")
        else:
            logger.debug(f"Command success: {command}")

        return result
