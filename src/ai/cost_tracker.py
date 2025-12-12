from src.shared.logger import logger
from typing import Dict, Any, Union

class CostTracker:
    # Gemini-2.5-Flash Pricing (aus Doku)
    INPUT_PRICE_PER_1M = 0.075  # $0.075 pro 1M input tokens
    OUTPUT_PRICE_PER_1M = 0.30   # $0.30 pro 1M output tokens

    def __init__(self, cost_limit_usd: float = 100.0):
        self.cost_limit_usd = cost_limit_usd
        self.total_cost = 0.0
        self.input_tokens = 0
        self.output_tokens = 0

    def calculate_cost(self, input_tokens: int, output_tokens: int) -> float:
        """Berechne Cost für eine API-Call"""
        input_cost = (input_tokens / 1_000_000) * self.INPUT_PRICE_PER_1M
        output_cost = (output_tokens / 1_000_000) * self.OUTPUT_PRICE_PER_1M
        total = input_cost + output_cost

        self.input_tokens += input_tokens
        self.output_tokens += output_tokens
        self.total_cost += total

        return total

    def check_limit(self) -> bool:
        """Prüfe ob Cost-Limit überschritten"""
        if self.total_cost > self.cost_limit_usd:
            logger.error(f"Cost limit exceeded: ${self.total_cost:.2f}/${self.cost_limit_usd:.2f}")
            return False
        return True

    def get_stats(self) -> Dict[str, Union[str, Dict[str, int]]]:
        return {
            "total_cost": f"${self.total_cost:.2f}",
            "limit": f"${self.cost_limit_usd:.2f}",
            "remaining": f"${self.cost_limit_usd - self.total_cost:.2f}",
            "tokens": {
                "input": self.input_tokens,
                "output": self.output_tokens,
                "total": self.input_tokens + self.output_tokens
            }
        }
