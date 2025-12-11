import json
from pathlib import Path
from typing import Dict, Any, List
from src.shared.logger import logger
from src.shared.models import Learnings

class LearningsStore:
    """Manages persistent learnings."""

    def __init__(self):
        self.base_dir = Path("learnings")
        if not self.base_dir.exists():
            self.base_dir.mkdir(parents=True, exist_ok=True)

        self.patterns_file = self.base_dir / "successful_patterns.json"
        self.failures_file = self.base_dir / "failed_approaches.json"
        self.history_file = self.base_dir / "objective_history.json"

    def load_learnings(self) -> Learnings:
        """Loads all learnings into memory."""
        return Learnings(
            successful_patterns=self._load_file(self.patterns_file),
            failed_approaches=self._load_file(self.failures_file),
            objective_history=self._load_file(self.history_file)
        )

    def _load_file(self, path: Path) -> List[Dict[str, Any]]:
        if not path.exists():
            return []
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except Exception as e:
            logger.error(f"Failed to load learnings from {path}: {e}")
            return []

    def record_success(self, pattern: Dict[str, Any]):
        """Records a successful pattern."""
        current = self._load_file(self.patterns_file)
        current.append(pattern)
        self._write_file(self.patterns_file, current)

    def record_failure(self, failure: Dict[str, Any]):
        """Records a failed approach."""
        current = self._load_file(self.failures_file)
        current.append(failure)
        self._write_file(self.failures_file, current)

    def _write_file(self, path: Path, data: Any):
        path.write_text(json.dumps(data, indent=2), encoding="utf-8")
