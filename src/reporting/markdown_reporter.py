from datetime import datetime
import os
import aiofiles
from typing import Dict, Any, List, Optional
from src.shared.logger import logger
from src.shared.models import ObjectiveSpec

class MarkdownReporter:
    """Generates and updates Markdown status reports."""

    def __init__(self, runs_dir: str, run_id: str):
        self.runs_dir = runs_dir
        self.run_id = run_id
        self.start_time = datetime.now()
        # Ensure directory exists
        self.status_file_path = os.path.join(runs_dir, run_id, "status.md")
        os.makedirs(os.path.dirname(self.status_file_path), exist_ok=True)
        self.objective: Optional[ObjectiveSpec] = None # Will be set by set_objective or inferred
        self.status = "PENDING"
        self.progress = 0
        self.applied_learnings = []

    def set_objective(self, objective: ObjectiveSpec):
        self.objective = objective

    def _format_duration(self, seconds: float) -> str:
        m, s = divmod(seconds, 60)
        h, m = divmod(m, 60)
        return f"{int(h):02d}:{int(m):02d}:{int(s):02d}"

    async def update_status(self, iteration, execution_result, evaluation):
        """Update status.md nach jeder Iteration"""
        if not self.objective:
            logger.warning("Objective not set for reporter. Using defaults.")
            # Should ideally be set before calling update_status

        elapsed_time = (datetime.now() - self.start_time).total_seconds()

        # Calculate progress (rough estimation based on criteria or iterations)
        met_count = len(evaluation.met_criteria)
        total_count = len(self.objective.success_criteria) if self.objective else 1
        if self.objective:
             self.progress = int((met_count / total_count) * 100)
             if iteration >= self.objective.configuration.max_iterations:
                 self.status = "COMPLETED" if evaluation.success else "FAILED" # Or MAX_ITERATIONS
             elif evaluation.success:
                 self.status = "COMPLETED"
             else:
                 self.status = "RUNNING"

        status_content = f"""# Status: {self.objective.title if self.objective else self.run_id}

**Objective ID:** {self.run_id}
**Start Time:** {self.start_time.isoformat()}
**Current Iteration:** {iteration} / {self.objective.configuration.max_iterations if self.objective else '?'}
**Elapsed:** {self._format_duration(elapsed_time)}
**Progress:** {self.progress}%
**Status:** {self.status}

## Success Criteria Progress

| Criterion | Target | Current | Status | Tolerance |
|-----------|--------|---------|--------|-----------|
"""

        # Baue Tabelle aus Evaluation
        if self.objective:
            for criterion in self.objective.success_criteria:
                is_met = any(c.name == criterion.name for c in evaluation.met_criteria)
                status_icon = "✅" if is_met else "❌"
                current_val = evaluation.metrics.get(criterion.name, 'N/A')
                tolerance_val = 'N/A'
                if criterion.tolerance:
                     if hasattr(criterion.tolerance, 'value'):
                         tolerance_val = str(criterion.tolerance.value)
                     else:
                         tolerance_val = str(criterion.tolerance)

                status_content += f"| {criterion.name} | {criterion.target_value}{criterion.unit or ''} | {current_val} | {status_icon} | {tolerance_val} |\n"

        # Last Actions
        status_content += "\n## Last Actions (Iteration {})\n\n".format(iteration)

        # execution_result might be a dict or object. The prompt uses dict syntax for executed_actions items.
        # But in our ObjectiveRunner we are constructing it. Let's assume it has .executed_actions (list of dicts)

        actions = getattr(execution_result, 'executed_actions', [])

        for i, action in enumerate(actions, 1):
            # Action is a dict as per our upcoming ObjectiveRunner change
            cmd = action.get('command', 'unknown')
            exit_code = action.get('exit_code', 'unknown')
            output = action.get('output', '')
            duration = action.get('duration_ms', 'N/A')

            status_content += f"**Command {i}:** `{cmd}`\n"
            status_content += f"- Exit Code: {exit_code}\n"
            status_content += f"- Output: {output[:100]}...\n" if len(output) > 100 else f"- Output: {output or '(empty)'}\n"
            status_content += f"- Duration: {duration}ms\n\n"

        # Next Steps (aus Gemini)
        gemini_next_steps = getattr(execution_result, 'gemini_next_steps', None)
        if gemini_next_steps:
            status_content += f"## Next Steps\n{gemini_next_steps}\n\n"

        # Learnings Applied
        # We need to populate self.applied_learnings somewhere or pass it in.
        # The prompt implies self.applied_learnings is a member.
        if hasattr(self, 'applied_learnings') and self.applied_learnings:
            status_content += "## Learnings Applied\n"
            for pattern in self.applied_learnings[-3:]:
                # pattern is a dict
                pat_text = pattern.get('pattern', 'N/A')
                success_rate = pattern.get('success_rate', 0)
                status_content += f"- Pattern: {pat_text}\n"
                status_content += f"- Success Rate: {success_rate*100:.0f}%\n\n"

        # System Snapshots
        status_content += f"## System Snapshots\n"
        status_content += f"- Before: [snapshot_before.json](snapshots/before.json)\n"
        status_content += f"- After: [snapshot_after.json](snapshots/after.json)\n\n"

        # Timestamp
        status_content += f"---\nLast Updated: {datetime.now().isoformat()}\n"

        # Schreibe zu Datei
        async with aiofiles.open(self.status_file_path, 'w') as f:
            await f.write(status_content)

        logger.info(f"Updated {self.status_file_path}")
