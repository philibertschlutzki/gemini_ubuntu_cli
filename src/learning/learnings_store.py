import json
from pathlib import Path
from typing import Dict, Any, List
from src.shared.logger import logger
# from src.shared.models import Learnings # Removed as Learnings model is missing

class LearningsStore:
    """Manages persistent learnings."""

    def __init__(self):
        self.base_dir = Path("learnings")
        if not self.base_dir.exists():
            self.base_dir.mkdir(parents=True, exist_ok=True)

        self.patterns_file = self.base_dir / "successful_patterns.json"
        self.failures_file = self.base_dir / "failed_approaches.json"
        self.history_file = self.base_dir / "objective_history.json"

    def load_learnings(self) -> Dict[str, List[Dict[str, Any]]]:
        """Loads all learnings into memory."""
        # Returning a simple dict instead of typed Learnings model for now
        return {
            "successful_patterns": self._load_file(self.patterns_file),
            "failed_approaches": self._load_file(self.failures_file),
            "objective_history": self._load_file(self.history_file)
        }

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

    def get_relevant_learnings(self, objective: Any) -> List[Any]:
        """
        Returns relevant learnings for a given objective.
        This is a simplified version that just returns all successful patterns.
        In the future, this should use vector similarity or tagging.
        """
        # Load from patterns file which contains objects with 'context', 'successful_action', etc.
        # We need to return objects compatible with LearningEntry if we want to be strict,
        # or just dictionaries. The PromptOptimizer expects list of LearningEntry or similar structure
        # if using the typed version, but here we are using dictionaries.

        # Let's return raw list of dicts for now.
        return self._load_file(self.patterns_file)

    def _write_file(self, path: Path, data: Any):
        path.write_text(json.dumps(data, indent=2), encoding="utf-8")
