from typing import Dict, Any
from src.shared.config import settings
from src.shared.logger import logger

class CostTracker:
    """Tracks token usage and estimated costs for Gemini API calls."""

    def __init__(self):
        self.total_input_tokens = 0
        self.total_output_tokens = 0
        # Estimated cost per 1k tokens for Gemini 1.5 Flash (Example rates, update as needed)
        # Input: $0.00035 / 1K chars (~$0.0001 per 1k tokens?)
        # Let's use placeholders. $0.075 per 1M input, $0.30 per 1M output for Flash (approx)
        self.input_cost_per_million = 0.075
        self.output_cost_per_million = 0.30

    def add_usage(self, input_tokens: int, output_tokens: int):
        self.total_input_tokens += input_tokens
        self.total_output_tokens += output_tokens
        self.check_budget()

    def get_total_cost(self) -> float:
        input_cost = (self.total_input_tokens / 1_000_000) * self.input_cost_per_million
        output_cost = (self.total_output_tokens / 1_000_000) * self.output_cost_per_million
        return input_cost + output_cost

    def check_budget(self):
        current_cost = self.get_total_cost()
        if current_cost > settings.GEMINI_COST_LIMIT_USD:
            logger.warning(f"Cost limit exceeded! Current: ${current_cost:.4f}, Limit: ${settings.GEMINI_COST_LIMIT_USD}")
            # In a real scenario, we might raise an exception or trigger a shutdown signal
            # raise CostLimitExceededError(...)
            pass

    def get_metrics(self) -> Dict[str, Any]:
        return {
            "total_input_tokens": self.total_input_tokens,
            "total_output_tokens": self.total_output_tokens,
            "total_cost_usd": self.get_total_cost()
        }
