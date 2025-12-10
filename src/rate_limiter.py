"""
Rate limiter module.
Manages API request quotas and rate limits using persistent storage.
"""

import json
import time
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, Any
from src.config import settings
from src.logger import get_logger

logger = get_logger(__name__)

RATE_LIMIT_FILE = settings.BASE_DIR / "data" / "rate_limit_state.json"

class RateLimiter:
    def __init__(self):
        self.state = self._load_state()

    def _load_state(self) -> Dict[str, Any]:
        """Loads rate limit state from file."""
        if not RATE_LIMIT_FILE.exists():
            return self._init_state()

        try:
            with open(RATE_LIMIT_FILE, 'r') as f:
                content = f.read()
                if not content.strip():
                     return self._init_state()
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            return self._init_state()

    def _init_state(self) -> Dict[str, Any]:
        """Initializes default state."""
        return {
            "requests_today": 0,
            "requests_hour": 0,
            "requests_minute": 0,
            "last_reset_day": datetime.utcnow().date().isoformat(),
            "last_reset_hour": datetime.utcnow().strftime("%Y-%m-%dT%H"),
            "last_reset_minute": datetime.utcnow().strftime("%Y-%m-%dT%H:%M"),
        }

    def _save_state(self):
        """Saves current state to file."""
        try:
            with open(RATE_LIMIT_FILE, 'w') as f:
                json.dump(self.state, f)
        except Exception as e:
            logger.error(f"Failed to save rate limit state: {e}")

    def _reset_counters_if_needed(self):
        """Resets counters based on time windows."""
        now = datetime.utcnow()
        today = now.date().isoformat()
        this_hour = now.strftime("%Y-%m-%dT%H")
        this_minute = now.strftime("%Y-%m-%dT%H:%M")

        # Ensure keys exist if state was corrupted or old
        if "last_reset_day" not in self.state:
             self.state = self._init_state()

        if self.state["last_reset_day"] != today:
            self.state["requests_today"] = 0
            self.state["last_reset_day"] = today

        if self.state["last_reset_hour"] != this_hour:
            self.state["requests_hour"] = 0
            self.state["last_reset_hour"] = this_hour

        if self.state["last_reset_minute"] != this_minute:
            self.state["requests_minute"] = 0
            self.state["last_reset_minute"] = this_minute

    def check_rate_limit(self) -> bool:
        """Checks if request is allowed."""
        self._reset_counters_if_needed()

        if self.state["requests_today"] >= settings.RATE_LIMIT_REQUESTS_PER_DAY:
            logger.warning("Daily rate limit exceeded")
            return False

        if self.state["requests_hour"] >= settings.RATE_LIMIT_REQUESTS_PER_HOUR:
            logger.warning("Hourly rate limit exceeded")
            return False

        if self.state["requests_minute"] >= settings.RATE_LIMIT_REQUESTS_PER_MINUTE:
            logger.warning("Minute rate limit exceeded")
            return False

        return True

    def increment_counter(self):
        """Increments request counters."""
        self._reset_counters_if_needed()
        self.state["requests_today"] += 1
        self.state["requests_hour"] += 1
        self.state["requests_minute"] += 1
        self._save_state()

    def get_quota_status(self) -> Dict[str, Any]:
        """Returns current quota status."""
        self._reset_counters_if_needed()

        # Calculate reset time (end of day UTC)
        now = datetime.utcnow()
        tomorrow = (now + timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)

        return {
            "allowed": self.check_rate_limit(),
            "requests_remaining_today": max(0, settings.RATE_LIMIT_REQUESTS_PER_DAY - self.state["requests_today"]),
            "requests_remaining_hour": max(0, settings.RATE_LIMIT_REQUESTS_PER_HOUR - self.state["requests_hour"]),
            "requests_remaining_minute": max(0, settings.RATE_LIMIT_REQUESTS_PER_MINUTE - self.state["requests_minute"]),
            "reset_at_utc": tomorrow.isoformat() + "Z"
        }
