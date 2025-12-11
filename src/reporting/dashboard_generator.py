from pathlib import Path
from datetime import datetime
from src.shared.config import settings
from src.shared.logger import logger

class DashboardGenerator:
    """Generates the main dashboard.md."""

    @staticmethod
    def generate():
        logger.debug("Generating dashboard...")
        if not settings.RUNS_DIRECTORY.exists():
            return

        runs = sorted(settings.RUNS_DIRECTORY.glob("*"), reverse=True)

        content = "# Execution Dashboard\n\n"
        content += f"**Last Update:** {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S UTC')}\n\n"

        content += "## Recent Runs\n\n"
        content += "| Run ID | Status |\n"
        content += "|--------|--------|\n"

        for run_dir in runs:
            if not run_dir.is_dir():
                continue

            # Try to read status from a status.json or status.md if we had parsed it
            # For now just list directories
            content += f"| {run_dir.name} | [View Status]({run_dir.name}/status.md) |\n"

        dashboard_path = settings.BASE_DIR / "dashboard.md"
        dashboard_path.write_text(content, encoding="utf-8")
