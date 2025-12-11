import asyncio
from typing import Callable, Awaitable
from src.shared.models import ExecutionResult
from src.shared.logger import logger

class RetryHandler:
    """Handles retry logic for command execution."""

    def __init__(self, max_retries: int = 3):
        self.max_retries = max_retries

    async def execute_with_retry(
        self,
        execute_func: Callable[..., Awaitable[ExecutionResult]],
        command: str,
        **kwargs
    ) -> ExecutionResult:
        """
        Executes a command with retries.
        """
        last_result = None

        for attempt in range(self.max_retries + 1):
            # Update kwargs with current retry attempt
            kwargs['retry_attempt'] = attempt

            result = await execute_func(command, **kwargs)
            last_result = result

            if result.exit_code == 0:
                return result

            if attempt < self.max_retries:
                logger.warning(
                    f"Command failed (Exit {result.exit_code}). Retrying {attempt + 1}/{self.max_retries}..."
                )
                await asyncio.sleep(1) # Simple backoff
            else:
                logger.error(f"Command failed after {self.max_retries} retries: {command}")

        return last_result # Return the last failure result
