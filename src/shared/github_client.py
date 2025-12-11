from typing import List
from src.execution.action_executor import ActionExecutor
from src.shared.logger import logger
from src.shared.config import settings

class GitHubClient:
    """Wrapper for Git operations."""

    @staticmethod
    async def add(files: List[str]):
        if not files:
            return

        # files can be paths relative to repo root
        cmd = f"git add {' '.join(files)}"
        await ActionExecutor.execute(cmd)

    @staticmethod
    async def commit(message: str):
        # Check if there are changes first?
        # git commit returns 1 if nothing to commit usually.
        cmd = f"git commit -m \"{message}\""
        result = await ActionExecutor.execute(cmd)
        if result.exit_code != 0:
            logger.debug("Nothing to commit or commit failed.")

    @staticmethod
    async def push():
        if not settings.GITHUB_TOKEN:
             # Assumes SSH or local setup if token not provided, or token configured in git config
             pass

        cmd = f"git push origin {settings.GITHUB_BRANCH}"
        result = await ActionExecutor.execute(cmd)
        if result.exit_code != 0:
            logger.warning(f"Git push failed: {result.stderr}")
