"""
Context Manager Module.
Builds the prompt context for Gemini.
"""

from src.shared.models import ObjectiveSpec, SystemState, SuccessCriterion, ExecutionResult
from typing import Dict, List, Any, Union
import json

class ContextManager:
    """Manages the context window and prompt building."""

    def format_top_5_patterns(self, learnings: Dict[str, Any]) -> str:
        if not learnings or not learnings.get('successful_patterns'):
            return "None available yet."

        result = ""
        for i, pattern in enumerate(learnings['successful_patterns'][:5], 1):
            result += f"{i}. {pattern.get('pattern', 'Unknown')}\n"
            result += f"   Success Rate: {pattern.get('success_rate', 0)*100:.0f}%\n"
        return result

    def format_top_3_failures(self, learnings: Dict[str, Any]) -> str:
        if not learnings or not learnings.get('failed_approaches'):
            return "None available yet."

        result = ""
        for i, approach in enumerate(learnings['failed_approaches'][:3], 1):
            result += f"{i}. {approach.get('approach', 'Unknown')}\n"
            result += f"   Why: {approach.get('recommendation', 'N/A')}\n"
        return result

    def build_full_context(self, objective: ObjectiveSpec, iteration: int, state: SystemState, learnings: Dict[str, Any]) -> str:
        """Build complete prompt for Gemini"""

        # Format system state
        if hasattr(state, 'model_dump_json'):
             state_json = state.model_dump_json(indent=2)
        elif hasattr(state, 'json'):
             state_json = state.json(indent=2)
        else:
             # Fallback if state is a dict or other object
             state_json = json.dumps(state, indent=2, default=str)

        context = f"""
    Objective: {objective.primary_goal}

    SUCCESS PATTERNS (apply these):
    {self.format_top_5_patterns(learnings)}

    FAILED APPROACHES (avoid these):
    {self.format_top_3_failures(learnings)}

    Current System State:
    {state_json}

    Your task: Generate next action plan
    """

        # Append detailed instructions and constraints (reused from original logic or kept simple as per prompt)
        # The prompt requested a specific structure, but we likely need the JSON format instruction for the parser to work.

        context += f"""

    CONSTRAINTS:
    - You have FULL SYSTEM ACCESS (sudo, root)
    - Max iterations remaining: {objective.configuration.max_iterations - iteration + 1}

    Format your response as JSON:
    {{
        "analysis": "Your analysis of current state",
        "next_action": "Single most impactful command",
        "explanation": "Why this action will help",
        "expected_outcome": "What we expect to see"
    }}
    """

        return context

    # Alias for backward compatibility if other modules call build_prompt
    def build_prompt(self, objective: ObjectiveSpec, current_state: Dict[str, Any],
                    iteration: int, history: List[ExecutionResult], learnings: Dict[str, Any] = None) -> str:
        # Map parameters to new method where possible
        # We assume current_state is a dict that looks like SystemState or can be dumped

        # NOTE: This is a best-effort compatibility layer.
        return self.build_full_context(
            objective=objective,
            iteration=iteration,
            state=current_state, # build_full_context handles dict via json.dumps
            learnings=learnings or {}
        )
