from src.shared.logger import logger
from typing import Dict

class TokenManager:
    def __init__(self, max_tokens_per_objective: int = 100000):
        self.max_tokens_per_objective = max_tokens_per_objective
        self.tokens_used = 0
        self.input_tokens = 0
        self.output_tokens = 0

    def count_input_tokens(self, text: str) -> int:
        """Approximiere Input-Token Count"""
        # Rough estimate: 4 chars = 1 token (für Englisch)
        tokens = len(text) // 4
        self.input_tokens += tokens
        self.tokens_used += tokens
        return tokens

    def count_output_tokens(self, text: str) -> int:
        """Zähle Output-Token nach Gemini-Response"""
        tokens = len(text) // 4
        self.output_tokens += tokens
        self.tokens_used += tokens
        return tokens

    def check_limit(self) -> bool:
        """Prüfe ob Token-Limit überschritten"""
        if self.tokens_used > self.max_tokens_per_objective:
            logger.error(f"Token limit exceeded: {self.tokens_used}/{self.max_tokens_per_objective}")
            return False
        return True

    def remaining_tokens(self) -> int:
        return self.max_tokens_per_objective - self.tokens_used

    def get_stats(self) -> Dict[str, int]:
        return {
            "total_used": self.tokens_used,
            "input": self.input_tokens,
            "output": self.output_tokens,
            "remaining": self.remaining_tokens(),
            "limit": self.max_tokens_per_objective
        }
