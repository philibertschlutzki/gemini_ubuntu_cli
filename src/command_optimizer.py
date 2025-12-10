"""
Command Optimizer module.
Tracks usage statistics and learns from patterns to optimize future commands.
"""

import json
import time
from typing import Dict, List, Optional
from datetime import datetime
from src.config import settings
from src.logger import get_logger

logger = get_logger(__name__)

class CommandOptimizer:
    def __init__(self):
        self.history_file = settings.COMMAND_HISTORY_FILE
        self.feedback_file = settings.FEEDBACK_LOG_FILE
        # Load history in memory? Might be too big eventually.
        # For now, we append to file.

    def track_usage(self, command_key: str, command_str: str, execution_time_ms: int, success: bool):
        """Records command usage stats."""
        entry = {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "command_key": command_key,
            "command": command_str,
            "execution_time_ms": execution_time_ms,
            "success": success
        }

        try:
            # Read existing
            data = []
            try:
                with open(self.history_file, 'r') as f:
                    data = json.load(f)
            except (FileNotFoundError, json.JSONDecodeError):
                data = []

            data.append(entry)

            # Keep only last 1000 entries to prevent file explosion in this MVP
            if len(data) > 1000:
                data = data[-1000:]

            with open(self.history_file, 'w') as f:
                json.dump(data, f, indent=2)

        except Exception as e:
            logger.error(f"Failed to track usage: {e}")

    def add_feedback(self, command_id: str, rating: int, comment: str):
        """Adds user feedback."""
        entry = {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "command_id": command_id,
            "rating": rating,
            "comment": comment
        }

        try:
            data = []
            try:
                with open(self.feedback_file, 'r') as f:
                    data = json.load(f)
            except (FileNotFoundError, json.JSONDecodeError):
                data = []

            data.append(entry)

            with open(self.feedback_file, 'w') as f:
                json.dump(data, f, indent=2)

        except Exception as e:
            logger.error(f"Failed to save feedback: {e}")

    def analyze_patterns(self) -> Dict:
        """Analyzes usage patterns to find frequent or slow commands."""
        try:
            with open(self.history_file, 'r') as f:
                data = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return {"error": "No history available"}

        if not data:
             return {"message": "Not enough data"}

        cmd_counts = {}
        cmd_times = {}

        for entry in data:
            key = entry.get("command_key")
            # If key is a list (from chain), handle it
            if isinstance(key, list):
                key = "+".join(key)

            if key not in cmd_counts:
                cmd_counts[key] = 0
                cmd_times[key] = []

            cmd_counts[key] += 1
            if entry.get("success"):
                cmd_times[key].append(entry.get("execution_time_ms", 0))

        # Top 5 used
        sorted_counts = sorted(cmd_counts.items(), key=lambda x: x[1], reverse=True)[:5]

        # Slowest commands (avg time)
        avg_times = {}
        for key, times in cmd_times.items():
            if times:
                avg_times[key] = sum(times) / len(times)

        sorted_times = sorted(avg_times.items(), key=lambda x: x[1], reverse=True)[:5]

        suggestions = []
        if sorted_times and sorted_times[0][1] > 2000:
            suggestions.append(f"Command '{sorted_times[0][0]}' is slow (avg {int(sorted_times[0][1])}ms). Consider optimizing or caching.")

        return {
            "most_used_commands": [{"command": k, "count": v} for k, v in sorted_counts],
            "slowest_commands": [{"command": k, "avg_time_ms": int(v)} for k, v in sorted_times],
            "optimization_suggestions": suggestions
        }

command_optimizer = CommandOptimizer()
