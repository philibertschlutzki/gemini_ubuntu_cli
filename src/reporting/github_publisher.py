"""
src/reporting/github_publisher.py

Handles automatic pushing of status updates to GitHub every 10 minutes.
"""

import asyncio
import os
import time
from datetime import datetime
import logging
from typing import List

logger = logging.getLogger(__name__)


class GitHubPublisher:
    """
    Manages automatic pushing to GitHub repository.

    Features:
    - Async loop pushing every 10 minutes
    - Detects changed files
    - Creates meaningful commit messages
    - Handles git operations asynchronously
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
        self.last_push_time = 0
        self.push_interval = 600  # 10 minutes in seconds
        self.is_running = False

    async def start_auto_push(self) -> None:
        """
        Start the auto-push loop.

        Runs continuously, pushing changes every 10 minutes.
        """
        self.is_running = True
        logger.info("Starting auto-push loop (10 min interval)")

        while self.is_running:
            try:
                # Sleep first to allow some work to happen
                await asyncio.sleep(self.push_interval)

                if not self.is_running:
                    break

                # Check for changes
                changes = await self._get_changed_files()

                if changes:
                    logger.info(f"Found {len(changes)} changed files")

                    # Stage files
                    await self._git_add(changes)

                    # Create commit message
                    commit_msg = self._create_commit_message()

                    # Commit
                    await self._git_commit(commit_msg)

                    # Push
                    await self._git_push()

                    self.last_push_time = time.time()
                    logger.info(f"✅ Pushed to GitHub at {datetime.now()}")
                else:
                    logger.debug("No changes to push")

            except Exception as e:
                logger.error(f"Auto-push cycle failed: {str(e)}")
                # Continue anyway - don't break the loop

    async def force_push(self) -> None:
        """
        Force an immediate push regardless of changes.

        Used at the end of execution to ensure final results are saved.
        """
        logger.info("Force pushing final results")

        try:
            # We add typical report files
            files_to_add = ["status.md", "error.log", "dashboard.md", "snapshots/"]
            # Filter only those that exist
            existing_files = []
            for f in files_to_add:
                 if os.path.exists(os.path.join(self.repo_path, f)):
                     existing_files.append(f)

            if existing_files:
                await self._git_add(existing_files)
                await self._git_commit("Final update - execution complete")
                await self._git_push()
                logger.info("✅ Final results pushed")
            else:
                logger.info("No report files found to push.")

        except Exception as e:
            logger.error(f"Final push failed: {str(e)}")
            # We don't raise here to avoid crashing the main process at the very end

    def stop_auto_push(self) -> None:
        """Stop the auto-push loop gracefully."""
        self.is_running = False
        logger.info("Auto-push loop stopped")

    # ========== GIT OPERATIONS ==========

    async def _run_git_command(self, args: List[str]) -> (int, str, str):
        """Helper to run git commands asynchronously."""
        try:
            process = await asyncio.create_subprocess_exec(
                "git", *args,
                cwd=self.repo_path,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            stdout, stderr = await process.communicate()
            return process.returncode, stdout.decode().strip(), stderr.decode().strip()
        except Exception as e:
            logger.error(f"Git command failed: {e}")
            raise

    async def _get_changed_files(self) -> list:
        """
        Get list of changed files in the repository.

        Returns:
            List of file paths that have changed
        """
        try:
            returncode, stdout, stderr = await self._run_git_command(["status", "--porcelain"])

            if returncode != 0:
                logger.warning(f"git status failed: {stderr}")
                return []

            # Parse output: " M file.txt" -> "file.txt"
            changed = [
                line[3:].strip() for line in stdout.split('\n')
                if line.strip()
            ]

            return changed

        except Exception as e:
            logger.error(f"Failed to get changed files: {str(e)}")
            return []

    async def _git_add(self, files: list) -> None:
        """Stage files for commit."""
        try:
            # Add each file
            for file in files:
                await self._run_git_command(["add", file])

            logger.debug(f"Staged {len(files)} files")

        except Exception as e:
            logger.error(f"git add failed: {str(e)}")
            raise

    async def _git_commit(self, message: str) -> None:
        """Create a commit with the given message."""
        try:
            # Configure git if needed (local config)
            # This might be redundant if already configured, but ensures identity
            await self._run_git_command(["config", "user.email", "actions@gemini-cli.local"])
            await self._run_git_command(["config", "user.name", "Gemini CLI"])

            # Commit
            returncode, stdout, stderr = await self._run_git_command(["commit", "-m", message])

            if returncode == 0:
                logger.info(f"Committed: {message}")
            elif "nothing to commit" in stdout:
                logger.debug("Nothing to commit")
            else:
                logger.warning(f"git commit warning: {stderr}")

        except Exception as e:
            logger.error(f"git commit failed: {str(e)}")
            raise

    async def _git_push(self) -> None:
        """Push commits to remote repository."""
        try:
            # Use GITHUB_TOKEN for authentication if URL is not SSH
            # Assuming origin is set.

            returncode, stdout, stderr = await self._run_git_command(["push", "origin", self.branch])

            if returncode == 0:
                logger.info("Pushed to remote")
            else:
                logger.error(f"git push failed: {stderr}")
                # Don't raise here, just log error so loop continues

        except Exception as e:
            logger.error(f"git push failed: {str(e)}")
            # Don't raise

    def _create_commit_message(self) -> str:
        """Create a meaningful commit message."""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        return f"Auto-update: {timestamp}"
