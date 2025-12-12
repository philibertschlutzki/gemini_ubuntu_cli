"""
Retry Handler Module.
Implements retry logic with exponential backoff.
"""

import asyncio
import logging
from typing import Callable, Any

logger = logging.getLogger(__name__)

class RetryableError(Exception):
    """Exception that indicates an operation should be retried."""
    pass

class NonRetryableError(Exception):
    """Exception that indicates an operation should NOT be retried."""
    pass

class MaxRetriesExceeded(Exception):
    """Raised when max retries are exceeded."""
    pass

class RetryHandler:
    """Handles retries for operations."""

    @staticmethod
    async def retry_action(action_fn: Callable, max_retries: int = 3) -> Any:
        """
        Executes an async action with exponential backoff retry logic.

        Args:
            action_fn: The async function to execute.
            max_retries: Maximum number of retry attempts.

        Returns:
            The result of action_fn if successful.

        Raises:
            MaxRetriesExceeded: If all retries fail.
            NonRetryableError: If a non-retryable error occurs.
        """
        for attempt in range(1, max_retries + 1):
            try:
                return await action_fn()
            except RetryableError as e:
                if attempt < max_retries:
                    wait_time = 2 ** attempt  # 2, 4, 8 seconds...
                    logger.info(f"Attempt {attempt}/{max_retries}: Retry in {wait_time}s...")
                    await asyncio.sleep(wait_time)
                else:
                    raise MaxRetriesExceeded() from e
            except NonRetryableError:
                raise  # Don't retry
            # Note: Other exceptions are not caught here, assuming action_fn only raises known types
            # or we want them to bubble up immediately.
