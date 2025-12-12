import json
from pathlib import Path
from typing import Dict, Any, List, Union
from src.shared.logger import logger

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

    def _write_file(self, path: Path, data: Any):
        path.write_text(json.dumps(data, indent=2), encoding="utf-8")

    def _find_and_update_pattern(self, patterns: List[Dict[str, Any]], key: str,
                                 context: Union[str, List[str]], success: bool):
        found = False
        for p in patterns:
            # Match by pattern string or successful_action command
            if p.get("pattern") == key or p.get("successful_action") == key:
                if success:
                    p["success_count"] = p.get("success_count", 0) + 1

                p["total_attempts"] = p.get("total_attempts", 0) + 1

                # Merge contexts
                existing_ctx = p.get("contexts", [])
                if isinstance(existing_ctx, str):
                    existing_ctx = [existing_ctx]

                new_contexts = context if isinstance(context, list) else [context]
                for ctx in new_contexts:
                    if ctx and ctx not in existing_ctx:
                        existing_ctx.append(ctx)
                p["contexts"] = existing_ctx

                found = True
                break

        if not found:
            # Create new entry
            new_entry = {
                "pattern": key,
                "successful_action": key, # Using key as action if not separate
                "success_count": 1 if success else 0,
                "total_attempts": 1,
                "contexts": context if isinstance(context, list) else ([context] if context else [])
            }
            patterns.append(new_entry)

    def record_success(self, learning_entry: Dict[str, Any]):
        """Records a successful pattern."""
        current = self._load_file(self.patterns_file)

        # Determine the key to use for identifying the pattern
        # Prompt example uses a description. If available, use it. Else use action.
        key = learning_entry.get("pattern") or learning_entry.get("successful_action")

        if not key:
            logger.warning("Attempted to record success without pattern or action.")
            return

        self._find_and_update_pattern(current, key, learning_entry.get("context", []), success=True)
        self._write_file(self.patterns_file, current)

    def record_failure(self, learning_entry: Dict[str, Any]):
        """Records a failed approach."""
        # Note: The prompt specifically mentions storing "Successful Pattern" with "Success Rate".
        # This implies we track successes AND failures for the same pattern in the SAME list
        # (or at least update the stats).
        # However, typically 'failed_approaches' might track things that NEVER work.
        # But to get a rate like 80%, we need to record failures against the "successful_patterns"
        # database if it was a known pattern that failed this time?

        # If the failure corresponds to a pattern we consider "potentially successful" but failed this time,
        # we should update the stats in successful_patterns.
        # But if it's a completely wrong approach, it goes to failures_file.

        # For simplicity and to satisfy "Success Rate", I will check if the pattern exists in successful_patterns.
        # If so, update it (success_count doesn't increase, total_attempts increases).
        # Also store in failed_approaches as a log.

        key = learning_entry.get("pattern") or learning_entry.get("successful_action")
        if key:
            patterns = self._load_file(self.patterns_file)
            # Check if this pattern is tracked as a "successful pattern"
            for p in patterns:
                if p.get("pattern") == key or p.get("successful_action") == key:
                    p["total_attempts"] = p.get("total_attempts", 0) + 1
                    # Update contexts if needed
                    self._write_file(self.patterns_file, patterns)
                    break

        # Also log to specific failures file
        current = self._load_file(self.failures_file)
        current.append(learning_entry)
        self._write_file(self.failures_file, current)

    def get_formatted_patterns(self) -> str:
        """
        Returns patterns formatted for the prompt.
        Format:
        SUCCESSFUL PATTERNS FROM HISTORY:
        Pattern 1: Reduce worker processes (80% success rate)
        """
        patterns = self._load_file(self.patterns_file)
        if not patterns:
            return ""

        lines = ["SUCCESSFUL PATTERNS FROM HISTORY:"]
        for p in patterns:
            name = p.get("pattern") or p.get("successful_action")
            success = p.get("success_count", 0)
            total = p.get("total_attempts", 0)
            rate = (success / total * 100) if total > 0 else 0
            lines.append(f"Pattern: {name} ({int(rate)}% success rate)")

        return "\n".join(lines)
