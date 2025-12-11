from src.shared.config import settings
from src.shared.logger import logger

class TokenManager:
    """Tracks token usage and cost."""

    # Approximate costs for Gemini 1.5 Flash (Example rates)
    # Input: $0.35 / 1M tokens
    # Output: $0.70 / 1M tokens
    COST_INPUT_PER_1M = 0.35
    COST_OUTPUT_PER_1M = 0.70

    def __init__(self):
        self.input_tokens = 0
        self.output_tokens = 0

    def track_usage(self, input_tok: int, output_tok: int):
        self.input_tokens += input_tok
        self.output_tokens += output_tok
        self.check_budget()

    @property
    def total_cost(self) -> float:
        input_cost = (self.input_tokens / 1_000_000) * self.COST_INPUT_PER_1M
        output_cost = (self.output_tokens / 1_000_000) * self.COST_OUTPUT_PER_1M
        return input_cost + output_cost

    def check_budget(self):
        if self.total_cost > settings.GEMINI_COST_LIMIT_USD:
            logger.warning(f"Cost limit exceeded! Current: ${self.total_cost:.4f}, Limit: ${settings.GEMINI_COST_LIMIT_USD}")
            # Could trigger stop logic
