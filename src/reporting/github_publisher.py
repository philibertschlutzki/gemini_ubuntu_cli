"""
src/reporting/github_publisher.py

Handles automatic pushing of status updates to GitHub.
"""

import asyncio
import os
import json
import re
import logging
import subprocess
from datetime import datetime
from typing import List, Dict, Optional

from src.shared.exceptions import GitPushTimeoutException, GitOperationFailedException

logger = logging.getLogger(__name__)

class GitHubPublisher:
    """
    Manages automatic pushing to GitHub repository.
    """

    def __init__(
        self,
        repo_path: str,
        github_token: str,
        branch: str = "main",
        run_id: str = None,
        objective_name: str = "Objective"
    ):
        self.repo_path = repo_path
        self.github_token = github_token
        self.branch = branch
        self.run_id = run_id
        self.objective_name = objective_name
        self.run_dir = f"runs/{self.run_id}" if run_id else None

        # Max iterations is not strictly available here without passing it,
        # but the prompt requires using it in _create_initial_status.
        # We'll default to '?' or accept it in init if needed.
        self.max_iterations = "?"

    def initialize_run_structure(self):
        """Erstelle die komplette runs/{run_id} Struktur"""

        if not self.run_id:
            logger.warning("No run_id provided, skipping structure initialization")
            return

        # Erstelle Verzeichnisse
        os.makedirs(f"{self.run_dir}/snapshots", exist_ok=True)
        os.makedirs(f"{self.run_dir}/logs", exist_ok=True)

        # Erstelle .gitignore für große Files
        gitignore_content = """*.log
*.tmp
*.cache
large_files/
"""

        with open(f"{self.run_dir}/.gitignore", 'w') as f:
            f.write(gitignore_content)

        # Erstelle Initial Status-Dateien
        self._create_initial_status()
        self._create_initial_error_log()

        logger.info(f"Initialized run structure: {self.run_dir}")

    def _create_initial_status(self):
        """Erstelle leere status.md"""
        status_content = f"""# Status: {self.objective_name}

**Objective ID:** {self.run_id}
**Start Time:** {datetime.now().isoformat()}
**Status:** INITIALIZING
**Current Iteration:** 0 / {self.max_iterations}

Execution starting...
"""

        with open(f"{self.run_dir}/status.md", 'w') as f:
            f.write(status_content)

    def _create_initial_error_log(self):
        """Erstelle leeres error.log"""
        with open(f"{self.run_dir}/error.log", 'w') as f:
            f.write(f"[{datetime.now().isoformat()}] INFO - Run initialized\\n")

    async def start_auto_push_scheduler(self):
        """Background task: push every 10 minutes"""
        logger.info("Starting auto-push scheduler (every 10 minutes)")

        while True:
            try:
                await asyncio.sleep(600)  # 10 minutes

                # Gather all changes
                files_to_push = self._collect_files_to_push()

                if files_to_push:
                    # Extract iteration and progress for commit message
                    iteration, progress = self._get_status_info()
                    commit_message = f"Auto-update: Iteration {iteration}, Progress {progress}%"

                    # Run blocking git operations in a thread
                    await asyncio.to_thread(self.commit_and_push, files_to_push, commit_message)
                    logger.info(f"✅ Auto-pushed {len(files_to_push)} files")

            except asyncio.CancelledError:
                logger.info("Auto-push scheduler cancelled")
                break
            except Exception as e:
                logger.error(f"❌ Auto-push failed: {str(e)}")
                # Continue loop despite error

    def _get_status_info(self) -> tuple[str, str]:
        """Extract iteration and progress from status.md"""
        iteration = "?"
        progress = "?"
        try:
            status_path = f"{self.run_dir}/status.md"
            if os.path.exists(status_path):
                with open(status_path, 'r') as f:
                    content = f.read()
                    # Look for "**Current Iteration:** X / Y"
                    iter_match = re.search(r"\*\*Current Iteration:\*\* (\d+)", content)
                    if iter_match:
                        iteration = iter_match.group(1)

                    # Look for "Progress: N%"
                    prog_match = re.search(r"Progress: (\d+)%", content)
                    if prog_match:
                        progress = prog_match.group(1)
        except Exception as e:
            logger.warning(f"Failed to parse status info: {e}")

        return iteration, progress

    # Alias for backward compatibility if needed, but start_auto_push_scheduler is preferred
    async def auto_push_loop(self):
        await self.start_auto_push_scheduler()

    def _collect_files_to_push(self) -> List[str]:
        """Sammle alle modifizierten Files zum Pushen"""

        files = []

        if not self.run_dir:
            return files

        # Status.md
        if os.path.exists(f"{self.run_dir}/status.md"):
            files.append(f"{self.run_dir}/status.md")

        # Error.log
        if os.path.exists(f"{self.run_dir}/error.log"):
            files.append(f"{self.run_dir}/error.log")

        # Snapshots
        if os.path.exists(f"{self.run_dir}/snapshots/before.json"):
            files.append(f"{self.run_dir}/snapshots/before.json")

        if os.path.exists(f"{self.run_dir}/snapshots/after.json"):
            files.append(f"{self.run_dir}/snapshots/after.json")

        # Execution log
        if os.path.exists(f"{self.run_dir}/execution_log.md"):
            files.append(f"{self.run_dir}/execution_log.md")

        # Dashboard
        if os.path.exists("dashboard.md"):
            files.append("dashboard.md")

        # Learnings
        if os.path.exists("learnings/successful_patterns.json"):
            files.append("learnings/successful_patterns.json")

        return files

    def commit_and_push(self, files: List[str], custom_message: str = None):
        """Committe und pushe Files zu GitHub"""

        try:
            # Set up environment with GIT_TOKEN if provided
            env = os.environ.copy()
            if self.github_token:
                env['GIT_TOKEN'] = self.github_token

            # Git add
            for file in files:
                subprocess.run(
                    ["git", "add", file],
                    cwd=self.repo_path,
                    check=True,
                    capture_output=True,
                    env=env
                )

            # Commit
            if custom_message is None:
                custom_message = f"Auto-update: Run {self.run_id} - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"

            # Ensure user config
            subprocess.run(
                ['git', 'config', 'user.email', 'bot@gemini-cli'],
                cwd=self.repo_path,
                check=False,
                capture_output=True,
                env=env
            )
            subprocess.run(
                ['git', 'config', 'user.name', 'Gemini CLI Bot'],
                cwd=self.repo_path,
                check=False,
                capture_output=True,
                env=env
            )

            subprocess.run(
                ["git", "commit", "-m", custom_message],
                cwd=self.repo_path,
                check=False,  # OK wenn nichts zu committen
                capture_output=True,
                env=env
            )

            # Push
            subprocess.run(
                ["git", "push", "-u", "origin", self.branch],
                cwd=self.repo_path,
                check=True,
                capture_output=True,
                timeout=30,
                env=env
            )

            logger.info(f"✅ Committed & pushed: {custom_message}")

        except subprocess.TimeoutExpired:
            logger.error("Git push timeout")
            raise GitPushTimeoutException("Git push timeout")
        except subprocess.CalledProcessError as e:
            logger.error(f"Git operation failed: {e.stderr}")
            raise GitOperationFailedException(str(e))

    def save_snapshot(self, snapshot_type: str, state_data: dict):
        """Speichere System-State Snapshot"""

        if not self.run_dir:
            logger.warning("No run_id provided, cannot save snapshot")
            return

        # Validiere snapshot_type
        if snapshot_type not in ["before", "after"]:
            raise ValueError(f"Invalid snapshot type: {snapshot_type}")

        # Erstelle Snapshot mit Metadaten
        snapshot = {
            "type": snapshot_type,
            "timestamp": datetime.now().isoformat(),
            "run_id": self.run_id,
            "data": state_data
        }

        # Speichere zu JSON
        snapshot_path = f"{self.run_dir}/snapshots/{snapshot_type}.json"

        try:
            with open(snapshot_path, 'w') as f:
                json.dump(snapshot, f, indent=2, default=str)
            logger.info(f"Saved {snapshot_type} snapshot: {snapshot_path}")
        except Exception as e:
            logger.error(f"Failed to save snapshot: {e}")

    def get_snapshot(self, snapshot_type: str) -> dict:
        """Lade Snapshot"""

        if not self.run_dir:
            return None

        snapshot_path = f"{self.run_dir}/snapshots/{snapshot_type}.json"

        if not os.path.exists(snapshot_path):
            return None

        with open(snapshot_path, 'r') as f:
            return json.load(f)

    # Legacy/Compatibility methods (can be deprecated or aliased)
    def stop_auto_push(self):
        # The new loop runs until cancelled.
        # If this is called from outside to stop the task, the caller (ObjectiveRunner)
        # is responsible for cancelling the asyncio task.
        pass

    async def push_updates(self, objective_id: str):
         # Used by ObjectiveRunner at the end.
         # Re-use commit_and_push
         files = self._collect_files_to_push()
         if files:
            await asyncio.to_thread(self.commit_and_push, files, f"Final update: {objective_id}")
