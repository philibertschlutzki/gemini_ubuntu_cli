"""
Retry Handler Module.
Basic retry logic helper.
"""

import asyncio
import logging
from typing import Callable, Any

logger = logging.getLogger(__name__)

class RetryHandler:
    """Handles retries for operations."""

    @staticmethod
    async def run_with_retry(func: Callable, max_retries: int = 3, *args, **kwargs) -> Any:
        """
        Run a function with retries.
        """
        last_exception = None
        for attempt in range(1, max_retries + 1):
            try:
                return await func(*args, **kwargs)
            except Exception as e:
                last_exception = e
                if attempt < max_retries:
                     wait = 2 ** (attempt - 1)
                     logger.warning(f"Operation failed: {e}. Retrying in {wait}s...")
                     await asyncio.sleep(wait)

        raise last_exception
