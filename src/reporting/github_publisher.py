"""
src/reporting/github_publisher.py

Handles automatic pushing of status updates to GitHub every 10 minutes.
"""

import asyncio
import os
import time
from datetime import datetime
import logging
from typing import List, Dict

logger = logging.getLogger(__name__)

class GitError(Exception):
    pass

class GitHubPublisher:
    """
    Manages automatic pushing to GitHub repository.
    """

    def __init__(
        self,
        repo_path: str,
        github_token: str,
        branch: str = "main"
    ):
        self.repo_path = repo_path
        self.github_token = github_token
        self.branch = branch
        self.running_objectives: Dict[str, bool] = {}

    async def start_auto_push_loop(self, objective_id: str):
        """Start 10-minute auto-push loop for objective"""

        self.running_objectives[objective_id] = True
        interval = 600  # 10 minutes

        logger.info(f"Started auto-push loop for {objective_id}")

        while self.running_objectives.get(objective_id):
            try:
                # Wait first? Or push immediately? Loop implies interval.
                # Assuming wait first.
                await asyncio.sleep(interval)

                if not self.running_objectives.get(objective_id):
                    break

                await self.push_updates(objective_id)

            except Exception as e:
                logger.error(f"Push failed: {e}")
                # Don't stop loop, retry in 10 min

        logger.info(f"Stopped auto-push loop for {objective_id}")

    async def push_updates(self, objective_id: str):
        """Push status.md, error.log, dashboard.md to GitHub"""

        files_to_push = [
            f'runs/{objective_id}/status.md',
            f'runs/{objective_id}/error.log',
            'dashboard.md'
        ]

        try:
            # 1. Stage files
            # Note: We need to make sure files exist relative to repo root
            # Assuming repo_path is root.

            staged_count = 0
            for file_path in files_to_push:
                full_path = os.path.join(self.repo_path, file_path)
                if os.path.exists(full_path):
                    await self._git_add(file_path)
                    staged_count += 1

            if staged_count == 0:
                logger.debug("No files to push")
                return

            # 2. Get iteration and progress info (stubbed or passed? Method signature doesn't take state)
            # We will use generic message if state not available

            # 3. Create meaningful commit message
            commit_msg = (
                f"Auto-update: {objective_id}\n"
                f"Timestamp: {datetime.now().isoformat()}"
            )

            # 4. Commit
            await self._git_commit(commit_msg)

            # 5. Push
            await self._git_push(self.branch)

            logger.info(f"Pushed {staged_count} files for {objective_id}")

        except GitError as e:
            logger.error(f"Git error: {e}")
            if "conflict" in str(e).lower() or "rejected" in str(e).lower():
                # Try to pull and retry
                logger.info("Attempting pull-rebase due to conflict/rejection...")
                try:
                    await self._git_pull()
                    await self._git_push(self.branch)
                except Exception as inner_e:
                     logger.error(f"Retry push failed: {inner_e}")
            else:
                # Log but don't crash caller
                pass

    def stop_auto_push_loop(self, objective_id: str):
        """Stop auto-push loop for objective"""
        if objective_id in self.running_objectives:
            self.running_objectives[objective_id] = False

    # Alias for compatibility with my ObjectiveRunner call
    def stop_auto_push(self):
        # Stop all?
        for k in self.running_objectives:
            self.running_objectives[k] = False

    # ========== GIT OPERATIONS ==========

    async def _run_git(self, args: List[str]) -> (int, str, str):
        process = await asyncio.create_subprocess_exec(
            "git", *args,
            cwd=self.repo_path,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
            env={**os.environ, 'GIT_TOKEN': self.github_token} if self.github_token else os.environ
        )
        stdout, stderr = await process.communicate()
        return process.returncode, stdout.decode(errors='replace'), stderr.decode(errors='replace')

    async def _git_add(self, file_path: str):
        """Stage file in git"""
        rc, out, err = await self._run_git(['add', file_path])
        if rc != 0:
            raise GitError(f"git add failed: {err}")

    async def _git_commit(self, message: str):
        """Commit staged changes"""
        # Ensure user config
        await self._run_git(['config', 'user.email', 'bot@gemini-cli'])
        await self._run_git(['config', 'user.name', 'Gemini CLI Bot'])

        rc, out, err = await self._run_git(['commit', '-m', message])
        if rc != 0 and "nothing to commit" not in out:
            raise GitError(f"git commit failed: {err}")

    async def _git_push(self, branch: str):
        """Push to remote"""
        # If using token, we might need to modify remote URL or rely on credential helper
        # Assuming SSH or Token in ENV
        rc, out, err = await self._run_git(['push', 'origin', branch])
        if rc != 0:
            raise GitError(f"git push failed: {err}")

    async def _git_pull(self):
        """Pull from remote"""
        rc, out, err = await self._run_git(['pull', '--rebase', 'origin', self.branch])
        if rc != 0:
            raise GitError(f"git pull failed: {err}")
