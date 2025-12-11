import time
from typing import List
from src.shared.config import settings
from src.shared.github_client import GitHubClient
from src.shared.logger import logger

class GitHubPublisher:
    """Handles periodic GitHub updates."""

    def __init__(self):
        self.last_push = time.time()
        self.interval = settings.AUTO_COMMIT_INTERVAL_MINUTES * 60
        self.client = GitHubClient()

    async def publish_update(self, files: List[str], message: str, force: bool = False):
        """Commits and pushes changes if interval has passed or forced."""
        if force or (time.time() - self.last_push > self.interval):
            logger.info("Publishing updates to GitHub...")
            await self.client.add(files)
            await self.client.commit(message)
            await self.client.push()
            self.last_push = time.time()
