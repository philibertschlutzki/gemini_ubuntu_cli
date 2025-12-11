from typing import List

class ContextManager:
    """Manages the context and history for the AI."""

    def __init__(self):
        self.history: List[str] = []

    def add_entry(self, entry: str):
        """Adds an entry to the history."""
        self.history.append(entry)

    def get_recent_history(self, limit: int = 10) -> List[str]:
        """Returns the most recent history entries."""
        return self.history[-limit:]

    def clear(self):
        self.history = []
