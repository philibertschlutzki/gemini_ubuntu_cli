from datetime import datetime
from pathlib import Path

class ErrorLogger:
    """Logs detailed errors for a specific run."""

    def __init__(self, run_dir: Path):
        self.log_file = run_dir / "error.log"
        # Ensure dir exists
        if not run_dir.exists():
            run_dir.mkdir(parents=True, exist_ok=True)

    def log_error(self, message: str, detail: str = ""):
        timestamp = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")
        entry = f"[{timestamp}] ERROR - {message}\n"
        if detail:
            # Indent detail
            indented = "\n".join(f"  {line}" for line in detail.splitlines())
            entry += f"{indented}\n"

        entry += "\n"

        with open(self.log_file, "a", encoding="utf-8") as f:
            f.write(entry)
