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
            Exception: Any other unhandled exception (if configured to pass through).
        """
        last_exception = None

        for attempt in range(1, max_retries + 1):
            try:
                return await action_fn()
            except RetryableError as e:
                last_exception = e
                if attempt < max_retries:
                    wait_time = 2 ** attempt  # 2, 4, 8 seconds...
                    logger.info(f"Attempt {attempt}/{max_retries}: Retry in {wait_time}s... (Error: {e})")
                    await asyncio.sleep(wait_time)
                else:
                    logger.error(f"Max retries ({max_retries}) exceeded for action.")
                    raise MaxRetriesExceeded(f"Failed after {max_retries} attempts: {e}") from e
            except NonRetryableError:
                raise  # Don't retry
            except Exception as e:
                # Decide if generic exceptions are retryable.
                # The prompt implies catching RetryableError specifically for the logic loop,
                # but usually we want to retry on network glitches etc.
                # For safety, unless wrapped in RetryableError, we might re-raise or treat as retryable?
                # The prompt example:
                # except RetryableError as e: ...
                # except NonRetryableError: raise

                # If we assume ONLY RetryableError triggers retry:
                # raise e

                # However, for robustness, often unexpected errors are transient.
                # But to follow the prompt strictly:
                # "except RetryableError as e:" -> handle backoff
                # "except NonRetryableError:" -> raise

                # I will treat generic Exception as potentially retryable if not NonRetryable,
                # OR I should assume the caller wraps things in RetryableError.
                # Given the prompt's snippet:
                # try: return await action_fn() except RetryableError...
                # This implies action_fn must raise RetryableError to trigger retry.

                # I will stick to the prompt's logic pattern.
                # But I'll also add a fallback for generic exceptions if they are not explicitly NonRetryable?
                # No, explicit is better. The caller should map exceptions to RetryableError if they want retries.
                # Wait, looking at `src/ai/gemini_async.py`, I raised `GeminiAPIError`.
                # If I want that to be retried, I need to wrap it or inherit.

                # For now, I will implement exact prompt logic for `retry_action`.
                raise e

        if last_exception:
             raise MaxRetriesExceeded(f"Failed after {max_retries} attempts") from last_exception

    # Compatibility with existing run_with_retry if needed
    @staticmethod
    async def run_with_retry(func: Callable, max_retries: int = 3, *args, **kwargs) -> Any:
        # Wrap func/args into a closure for retry_action
        async def wrapper():
            try:
                return await func(*args, **kwargs)
            except Exception as e:
                # Map all exceptions to RetryableError for this generic helper
                raise RetryableError(str(e)) from e

        try:
            return await RetryHandler.retry_action(wrapper, max_retries)
        except MaxRetriesExceeded as e:
            # Unwrap original exception if possible or just raise
            raise e.__cause__ if e.__cause__ else e
