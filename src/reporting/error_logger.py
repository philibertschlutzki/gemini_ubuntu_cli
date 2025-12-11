from datetime import datetime
from pathlib import Path
import os
import aiofiles
from typing import Dict, Any

class ErrorLogger:
    """Logs detailed errors for a specific run."""

    def __init__(self, runs_dir: str, run_id: str):
        self.runs_dir = runs_dir
        self.run_id = run_id
        self.log_file = os.path.join(runs_dir, run_id, "error.log")

        # Ensure dir exists
        os.makedirs(os.path.dirname(self.log_file), exist_ok=True)

    async def log_error(self, message: str, detail: str = ""):
        timestamp = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")
        entry = f"[{timestamp}] ERROR - {message}\n"
        if detail:
            # Indent detail
            indented = "\n".join(f"  {line}" for line in detail.splitlines())
            entry += f"{indented}\n"

        entry += "\n"

        async with aiofiles.open(self.log_file, "a", encoding="utf-8") as f:
            await f.write(entry)

    async def log_iteration_error(self, iteration: int, error: str, error_type: str):
        await self.log_error(f"Iteration {iteration} Failed ({error_type})", error)

    async def log_critical_error(self, error: str, error_type: str, traceback: str):
        await self.log_error(f"CRITICAL - {error_type}: {error}", traceback)

    async def log_action_error(self, action: Dict[str, Any], error: str):
        cmd = action.get("command", "unknown")
        await self.log_error(f"Action Failed: {cmd}", error)

    async def log_command_error(self, command: str, exit_code: int, stderr: str, stdout: str, duration: float, retry_count: int):
         detail = (
             f"Command: {command}\n"
             f"Exit Code: {exit_code}\n"
             f"Duration: {duration}ms\n"
             f"Retry: {retry_count}\n"
             f"Stdout: {stdout}\n"
             f"Stderr: {stderr}"
         )
         await self.log_error(f"Command Execution Failed", detail)
