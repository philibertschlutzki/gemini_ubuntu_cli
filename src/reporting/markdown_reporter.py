from datetime import datetime
import os
import aiofiles
from typing import Dict, Any, List, Optional
from src.shared.models import ExecutionStatus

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
        results: list,
        learnings: List[str] = None,
        measurements: Dict[str, Any] = None,
        max_iterations: int = 10
    ) -> None:
        """Updates the status.md file."""
        content = self._generate_markdown(status, state, action_plan, results, learnings, measurements, max_iterations)

        async with aiofiles.open(self.status_file_path, 'w') as f:
            await f.write(content)

    def _generate_markdown(
        self,
        status: ExecutionStatus,
        state: Dict[str, Any],
        action_plan: Dict[str, Any],
        results: list,
        learnings: List[str] = None,
        measurements: Dict[str, Any] = None,
        max_iterations: int = 10
    ) -> str:

        # Prepare template variables
        iteration = status.current_iteration
        progress = status.progress
        objective_name = status.objective_id # Use ID as name if not available separately

        # Success Criteria Table
        criteria_rows = ""
        if status.success_criteria_status:
            for criterion, passed in status.success_criteria_status.items():
                target = "N/A" # Ideally, we'd have the target from the ObjectiveSpec
                current_val = measurements.get(criterion, "N/A") if measurements else "N/A"
                status_icon = "✅" if passed else "❌"
                tolerance = "N/A"

                criteria_rows += f"| {criterion} | {target} | {current_val} | {status_icon} | {tolerance} |\n"
        else:
            criteria_rows = "| - | - | - | - | - |"

        # Last Actions
        action_details = ""
        if results:
            for result in results:
                action_details += f"- `{result.command}` (Exit: {result.exit_code})\n"
        elif action_plan and 'actions' in action_plan:
            for action in action_plan['actions']:
                action_details += f"- [PLANNED] `{action.get('command')}`\n"
        else:
            action_details = "No actions recorded."

        # Learnings
        learnings_text = ""
        if learnings:
            for learning in learnings:
                learnings_text += f"- {learning}\n"
        else:
            learnings_text = "No learnings yet."

        template = f"""
# Status: {objective_name}

Current Iteration: {iteration} / {max_iterations}
Progress: {progress}%

## Success Criteria
| Criterion | Target | Current | Status | Tolerance |
|-----------|--------|---------|--------|-----------|
{criteria_rows}

## Last Actions
{action_details}

## Learnings Applied
{learnings_text}

*(Updated: {datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC")})*
"""
        return template
