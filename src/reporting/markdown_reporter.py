from datetime import datetime
import os
import aiofiles
from typing import Dict, Any, List
from src.shared.models import ExecutionStatus, ObjectiveSpec

class MarkdownReporter:
    """Generates and updates Markdown status reports."""

    def __init__(self, runs_dir: str, run_id: str):
        self.runs_dir = runs_dir
        self.run_id = run_id
        self.status_file_path = os.path.join(runs_dir, run_id, "status.md")
        # Ensure directory exists
        os.makedirs(os.path.dirname(self.status_file_path), exist_ok=True)

    async def update_status(
        self,
        status: ExecutionStatus,
        state: Dict[str, Any],
        action_plan: Dict[str, Any],
        results: list
    ) -> None:
        """Updates the status.md file."""
        content = self._generate_markdown(status, state, action_plan, results)

        async with aiofiles.open(self.status_file_path, 'w') as f:
            await f.write(content)

    def _generate_markdown(
        self,
        status: ExecutionStatus,
        state: Dict[str, Any],
        action_plan: Dict[str, Any],
        results: list
    ) -> str:
        now = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC")

        md = f"# Status: {status.objective_id}\n\n"
        md += f"**Objective ID:** {status.objective_id}  \n"
        md += f"**Last Updated:** {now}  \n"
        md += f"**Status:** {status.status.value}  \n"
        # We assume max_iterations is available, but it's not in ExecutionStatus directly in current model
        # Just show current iteration
        md += f"**Iteration:** {status.current_iteration}  \n"
        md += f"**Progress:** {status.progress}%  \n"

        md += "\n## Success Criteria Progress\n"
        # Need to know the objective details or pass them in update_status
        # For now, listing status if available
        if status.success_criteria_status:
            md += "| Criterion | Status |\n|---|---|\n"
            for k, v in status.success_criteria_status.items():
                md += f"| {k} | {'✅' if v else '❌'} |\n"
        else:
            md += "No criteria status available.\n"

        md += "\n## Last Actions\n"
        if results:
            for i, result in enumerate(results):
                md += f"**Command {i+1}:** `{result.command}`\n"
                md += f"- Exit Code: {result.exit_code}\n"
                md += f"- Duration: {result.duration_ms}ms\n\n"
        elif action_plan:
             # Show planned actions if no results yet (though update_status called after execution)
             md += "Executing plan...\n"
        else:
             md += "No recent actions.\n"

        return md
