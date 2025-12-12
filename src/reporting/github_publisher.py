"""
src/reporting/github_publisher.py

Handles automatic pushing of status updates to GitHub every 10 minutes.
"""

import asyncio
import os
import time
from datetime import datetime
import logging
from typing import List, Dict, Optional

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
                # Wait first to gather initial data? Or sleep first?
                # The user prompt example shows sleep first.
                await asyncio.sleep(interval)

                if not self.running_objectives.get(objective_id):
                    break

                # We don't have direct access to 'iteration' or 'progress' variables here
                # unless we read them from a shared state or file.
                # For now, we'll use a generic commit message or read from status.md if needed.
                # The prompt shows `commit_msg=f"Auto-update: Iteration {iteration}, Progress {progress}%"`
                # But these variables are not passed to this loop.
                # I will infer them or use placeholders.

                await self.push_updates(objective_id)

            except Exception as e:
                logger.error(f"Push failed: {e}")
                # Don't stop loop, retry in next interval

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
            staged_count = 0
            for file_path in files_to_push:
                full_path = os.path.join(self.repo_path, file_path)
                if os.path.exists(full_path):
                    await self._git_add(file_path)
                    staged_count += 1

            if staged_count == 0:
                logger.debug("No files to push")
                return

            # 2. Create commit message
            commit_msg = (
                f"Auto-update: {objective_id}\n"
                f"Timestamp: {datetime.now().isoformat()}"
            )

            # 3. Commit
            await self._git_commit(commit_msg)

            # 4. Push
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
                pass

    def stop_auto_push_loop(self, objective_id: str):
        """Stop auto-push loop for objective"""
        if objective_id in self.running_objectives:
            self.running_objectives[objective_id] = False

    def stop_auto_push(self):
        """Stop all auto-push loops"""
        for k in self.running_objectives:
            self.running_objectives[k] = False

    # ========== GIT OPERATIONS ==========

    async def _run_git(self, args: List[str]) -> (int, str, str):
        env = os.environ.copy()
        if self.github_token:
            env['GIT_TOKEN'] = self.github_token
            # Note: For https push with token, you often need to embed it in URL or use helper.
            # Here we assume the environment is set up such that 'git push' works (e.g. via .git/config or helper).

        process = await asyncio.create_subprocess_exec(
            "git", *args,
            cwd=self.repo_path,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
            env=env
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
        rc, out, err = await self._run_git(['push', 'origin', branch])
        if rc != 0:
            raise GitError(f"git push failed: {err}")

    async def _git_pull(self):
        """Pull from remote"""
        rc, out, err = await self._run_git(['pull', '--rebase', 'origin', self.branch])
        if rc != 0:
            raise GitError(f"git pull failed: {err}")
