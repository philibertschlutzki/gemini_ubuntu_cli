from datetime import datetime
from src.shared.models import ExecutionStatus, ObjectiveSpec

class MarkdownReporter:
    """Generates Markdown status reports."""

    @staticmethod
    def generate_status_report(status: ExecutionStatus, objective: ObjectiveSpec) -> str:
        now = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC")

        md = f"# Status: {objective.title}\n\n"
        md += f"**Objective ID:** {status.objective_id}  \n"
        md += f"**Last Updated:** {now}  \n"
        md += f"**Status:** {status.status.value}  \n"
        md += f"**Iteration:** {status.current_iteration} / {objective.configuration.max_iterations}  \n"

        md += "\n## Success Criteria\n"
        for criteria in objective.success_criteria:
            # We don't have individual criteria status in ExecutionStatus yet,
            # but we can list them.
            md += f"- {criteria}\n"

        md += "\n## Recent Activity\n"
        # We would need to pass context/history here to show activity.
        # For now, just placeholder.
        md += "See execution logs for details.\n"

        return md
