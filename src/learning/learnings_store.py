import json
import os
from typing import List, Dict, Optional
from src.shared.logger import logger

class LearningsStore:
    def __init__(self, storage_path: str = "learnings"):
        self.storage_path = storage_path
        self.successful_patterns = {}
        self.failed_approaches = {}
        self._load_all()

    def _load_all(self):
        """Lade alle Learnings in Memory"""

        os.makedirs(self.storage_path, exist_ok=True)

        patterns_file = f"{self.storage_path}/successful_patterns.json"
        if os.path.exists(patterns_file):
            with open(patterns_file, 'r') as f:
                self.successful_patterns = json.load(f)

        logger.info("✅ Learnings loaded into memory")

    def add_successful_pattern(self, pattern: dict):
        """Füge erfolgreiches Pattern hinzu oder update"""

        pattern_key = pattern['pattern']

        if pattern_key in self.successful_patterns:
            existing = self.successful_patterns[pattern_key]
            existing['success_count'] = existing.get('success_count', 1) + 1
        else:
            # Initialize success_count if not present
            if 'success_count' not in pattern:
                pattern['success_count'] = 1
            self.successful_patterns[pattern_key] = pattern

        self._persist_patterns()

    def get_relevant_patterns(self, objective_context: str, top_k: int = 5) -> dict:
        """Hole Top-K relevante Patterns"""

        relevant = list(self.successful_patterns.values())
        relevant.sort(
            key=lambda x: x.get('success_rate', 0.5),
            reverse=True
        )

        return {
            'successful_patterns': relevant[:top_k],
            'failed_approaches': list(self.failed_approaches.values())[:3]
        }

    def _persist_patterns(self):
        """Speichere Patterns zu Disk"""
        with open(f"{self.storage_path}/successful_patterns.json", 'w') as f:
            json.dump(self.successful_patterns, f, indent=2, default=str)
