"""
Context Manager Module.
Orchestrates the construction of the Gemini context, managing state, learnings, and history.
"""

import json
from typing import Dict, Any, List, Optional
from src.shared.models import ObjectiveSpec, SystemState
from src.ai.prompt_builder import PromptBuilder
from src.learning.learnings_store import LearningsStore

class ContextManager:
    """
    Manages the context window for Gemini, integrating:
    1. Current System State
    2. Relevant Learnings (Patterns)
    3. Execution History
    4. Objective Specification
    """

    def __init__(self, learnings_store: LearningsStore):
        self.prompt_builder = PromptBuilder()
        self.learnings_store = learnings_store

    def build_context(self,
                      objective: ObjectiveSpec,
                      iteration: int,
                      state: SystemState,
                      history: List[Dict[str, Any]]) -> str:
        """
        Builds the full context string for the AI model.
        """
        # 1. Retrieve relevant learnings based on the objective
        learnings = self.learnings_store.get_relevant_patterns(
            objective.primary_goal
        )

        # 2. Use PromptBuilder to assemble the final prompt
        context = self.prompt_builder.build_full_context(
            objective=objective,
            iteration=iteration,
            state=state,
            learnings=learnings,
            history=history
        )

        return context
