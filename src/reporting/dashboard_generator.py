import asyncio
import os
import re
from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Dict, Any

from src.shared.config import settings
from src.shared.logger import logger

class DashboardGenerator:
    """Generates the main dashboard.md."""

    async def auto_generate_dashboard(self):
        """Generiere dashboard.md alle 10 Minuten"""

        while True:
            try:
                await asyncio.sleep(600)  # 10 Minuten
                self.generate_dashboard()
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Dashboard generation failed: {e}")

    def generate_dashboard(self):
        """Generiere komplettes Dashboard"""

        # Lade alle aktiven Runs
        runs = self._load_all_runs()

        dashboard = """# Execution Dashboard

## Current Status
- **Last Update:** {}
- **Active Objectives:** {}
- **Completed:** {}
- **Failed:** {}
- **Success Rate:** {:.1f}%

""".format(
            datetime.now().strftime("%Y-%m-%d %H:%M UTC"),
            len([r for r in runs if r.get('status') == 'RUNNING']),
            len([r for r in runs if r.get('status') == 'COMPLETED']),
            len([r for r in runs if r.get('status') == 'FAILED']),
            self._calculate_success_rate(runs)
        )

        # Running Objectives
        running_runs = [r for r in runs if r.get('status') == 'RUNNING']
        if running_runs:
            dashboard += "## Running Objectives\n\n"
            for i, run in enumerate(running_runs, 1):
                dashboard += f"### {i}. {run.get('name', run['run_id'])} (Iteration {run.get('current_iteration', '?')}/{run.get('max_iterations', '?')})\n"
                dashboard += f"- Status: RUNNING\n"
                dashboard += f"- Progress: {run.get('progress', 0)}%\n"
                dashboard += f"- Next Action: {run.get('next_action', 'N/A')}\n"
                dashboard += f"- ETA: {run.get('estimated_eta', 'N/A')}\n"
                dashboard += f"- [View Details](runs/{run['run_id']}/status.md)\n\n"

        # Recent Completions
        completed_runs = [r for r in runs if r.get('status') == 'COMPLETED']
        if completed_runs:
            dashboard += "## Recent Completions\n"
            # Sort by completion time (which might be modification time of status.md)
            for run in sorted(completed_runs, key=lambda x: x.get('last_updated', ''), reverse=True)[:5]:
                duration = run.get('duration', 'N/A')
                iterations = run.get('current_iteration', '?')
                dashboard += f"- ✅ {run.get('name', run['run_id'])} (Completed in {duration}, {iterations} iterations)\n"

        # Error Summary
        failed_runs = [r for r in runs if r.get('status') == 'FAILED']
        if failed_runs:
            dashboard += "\n## Error Summary\n"
            for run in failed_runs:
                dashboard += f"- {run.get('name', run['run_id'])}: {run.get('error_count', '?')} errors\n"
                dashboard += f"  [View Error Log](runs/{run['run_id']}/error.log)\n"

        # Performance Metrics
        dashboard += "\n## Performance Metrics\n\n"
        dashboard += "| Metric | Value |\n"
        dashboard += "|--------|-------|\n"

        total_tokens = sum(r.get('tokens_used', 0) for r in runs)
        # Assuming cost is a string like "$0.50" or just float. Let's handle both.
        total_cost = 0.0
        for r in runs:
             cost_str = str(r.get('cost', '0')).replace('$', '')
             try:
                 total_cost += float(cost_str)
             except ValueError:
                 pass

        dashboard += f"| Total Tokens Used | {total_tokens} / 5M |\n"
        dashboard += f"| Cost | ${total_cost:.2f} / $100 |\n"
        dashboard += f"| Avg Iteration Time | {self._calculate_avg_iteration_time(runs):.1f}m |\n"
        dashboard += f"| Success Rate | {self._calculate_success_rate(runs):.1f}% |\n"

        # Schreibe Dashboard
        dashboard_file = settings.BASE_DIR / 'dashboard.md'
        with open(dashboard_file, 'w') as f:
            f.write(dashboard)

        logger.info("✅ Dashboard generated")

    def _load_all_runs(self) -> List[Dict[str, Any]]:
        """Scans runs directory and parses status.md files."""
        runs = []
        runs_dir = settings.RUNS_DIRECTORY
        if not runs_dir.exists():
            return runs

        for run_dir in runs_dir.iterdir():
            if run_dir.is_dir():
                status_file = run_dir / "status.md"
                if status_file.exists():
                    try:
                        run_data = self._parse_status_file(status_file)
                        run_data['run_id'] = run_dir.name
                        # Check for error.log
                        error_log = run_dir / "error.log"
                        run_data['error_count'] = self._count_errors(error_log) if error_log.exists() else 0
                        runs.append(run_data)
                    except Exception as e:
                        logger.warning(f"Failed to parse {status_file}: {e}")
        return runs

    def _parse_status_file(self, filepath: Path) -> Dict[str, Any]:
        """Simple parser for status.md content."""
        content = filepath.read_text()
        data = {}

        # Parsing regexes based on MarkdownReporter output
        # # Status: {name}
        name_match = re.search(r'^# Status: (.*)$', content, re.MULTILINE)
        data['name'] = name_match.group(1).strip() if name_match else "Unknown"

        # **Current Iteration:** {curr} / {max}
        iter_match = re.search(r'\*\*Current Iteration:\*\* (\d+) / (\d+|\?)', content)
        if iter_match:
            data['current_iteration'] = int(iter_match.group(1))
            data['max_iterations'] = iter_match.group(2)

        # **Status:** {status}
        status_match = re.search(r'\*\*Status:\*\* (.*)$', content, re.MULTILINE)
        data['status'] = status_match.group(1).strip() if status_match else "UNKNOWN"

        # **Progress:** {progress}%
        prog_match = re.search(r'\*\*Progress:\*\* (\d+)%', content)
        data['progress'] = int(prog_match.group(1)) if prog_match else 0

        # **Elapsed:** {duration}
        elapsed_match = re.search(r'\*\*Elapsed:\*\* (.*)$', content, re.MULTILINE)
        data['duration'] = elapsed_match.group(1).strip() if elapsed_match else "N/A"

        # Last Updated: {timestamp}
        updated_match = re.search(r'Last Updated: (.*)$', content, re.MULTILINE)
        data['last_updated'] = updated_match.group(1).strip() if updated_match else ""

        # Parse metrics if available
        # - Tokens Used: {tokens}
        # - Estimated Cost: ${cost}
        tokens_match = re.search(r'- Tokens Used: (\d+)', content)
        data['tokens_used'] = int(tokens_match.group(1)) if tokens_match else 0

        cost_match = re.search(r'- Estimated Cost: \$([\d\.]+)', content)
        data['cost'] = float(cost_match.group(1)) if cost_match else 0.0

        return data

    def _count_errors(self, logpath: Path) -> int:
        try:
            return len(logpath.read_text().splitlines())
        except Exception:
            return 0

    def _calculate_success_rate(self, runs: List[Dict[str, Any]]) -> float:
        if not runs:
            return 0.0
        completed = len([r for r in runs if r.get('status') == 'COMPLETED'])
        return (completed / len(runs)) * 100

    def _calculate_avg_iteration_time(self, runs: List[Dict[str, Any]]) -> float:
        # This is hard to calculate accurately from just status.md without detailed logs
        # We'll use a placeholder or try to parse duration / iterations
        total_time_minutes = 0.0
        total_iterations = 0

        for run in runs:
            duration_str = run.get('duration', '0:00:00')
            try:
                # Format HH:MM:SS
                parts = list(map(int, duration_str.split(':')))
                if len(parts) == 3:
                    seconds = parts[0]*3600 + parts[1]*60 + parts[2]
                elif len(parts) == 2:
                    seconds = parts[0]*60 + parts[1]
                else:
                    seconds = 0

                total_time_minutes += seconds / 60.0
                total_iterations += run.get('current_iteration', 1)
            except ValueError:
                pass

        if total_iterations == 0:
            return 0.0
        return total_time_minutes / total_iterations
