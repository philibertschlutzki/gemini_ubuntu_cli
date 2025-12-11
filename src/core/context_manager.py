from typing import List, Optional
from src.shared.models import ObjectiveSpec, SystemState, ExecutionResult, ExecutionContext
from src.learning.prompt_optimizer import PromptOptimizer
from src.learning.learnings_store import LearningsStore

class ContextManager:
    """Manages the context and history for the AI, integrating learnings and system state."""

    def __init__(self, objective: ObjectiveSpec):
        self.objective = objective
        self.history: List[ExecutionResult] = []
        self.learnings_store = LearningsStore()

    def add_result(self, result: ExecutionResult):
        """Adds an execution result to the history."""
        self.history.append(result)

    def build_context(self, current_state: SystemState, iteration: int) -> ExecutionContext:
        """
        Builds the full execution context for the prompt builder.
        It does NOT build the prompt string itself, but provides the data structure.
        """
        # Get recent logs (simplified for now, ideally fetched from logger or file)
        recent_logs = [f"[{r.timestamp}] {r.command} -> {r.exit_code}" for r in self.history[-5:]]

        return ExecutionContext(
            objective=self.objective,
            current_state=current_state,
            recent_logs=recent_logs,
            history=self.history,
            iteration=iteration
        )

    def get_optimized_prompt(self, base_prompt: str) -> str:
        """
        Enriches the base prompt with learnings from the store.
        """
        learnings = self.learnings_store.get_relevant_learnings(self.objective)
        return PromptOptimizer.enrich_prompt(base_prompt, learnings, self.objective)

    def get_full_history(self) -> List[ExecutionResult]:
        return self.history
