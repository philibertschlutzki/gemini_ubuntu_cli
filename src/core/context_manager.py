"""
Context Manager Module.
Builds the prompt context for Gemini.
"""

from src.shared.models import ObjectiveSpec, SystemState, SuccessCriterion, ExecutionResult
from typing import Dict, List, Any, Union, Optional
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

    def format_history(self, history: List[Dict[str, Any]], limit: int = 5) -> str:
        """Format recent execution history."""
        if not history:
            return "No previous actions."

        result = ""
        # Take last 'limit' entries
        recent = history[-limit:]
        for i, entry in enumerate(recent, 1):
            status = "✅" if entry.get('success') else "❌"
            result += f"Step {entry.get('iteration')}: {status} {entry.get('action')}\n"
            result += f"   Result: {str(entry.get('stdout', '')).strip()[:200]}...\n" # Truncate output
            if entry.get('stderr'):
                result += f"   Error: {str(entry.get('stderr', '')).strip()[:200]}...\n"
        return result

    def build_full_context(self,
                           objective: ObjectiveSpec,
                           iteration: int,
                           state: SystemState,
                           learnings: Dict[str, Any],
                           history: Optional[List[Dict[str, Any]]] = None) -> str:
        """Build complete prompt for Gemini"""

        # Format system state
        if hasattr(state, 'model_dump_json'):
             state_json = state.model_dump_json(indent=2)
        elif hasattr(state, 'json'):
             state_json = state.json(indent=2)
        else:
             # Fallback if state is a dict or other object
             state_json = json.dumps(state, indent=2, default=str)

        # Truncate state if too large?
        # For now, we trust gemini-2.5-flash context window (1M tokens) is enough.

        context = f"""
    Objective: {objective.primary_goal}

    SUCCESS PATTERNS (apply these):
    {self.format_top_5_patterns(learnings)}

    FAILED APPROACHES (avoid these):
    {self.format_top_3_failures(learnings)}

    EXECUTION HISTORY (Last 5 steps):
    {self.format_history(history or [])}

    Current System State:
    {state_json}

    Your task: Generate next action plan
    """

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
        # history here is list of ExecutionResult objects, but build_full_context expects list of dicts (from self.execution_history in runner)

        history_dicts = []
        if history:
            for h in history:
                if isinstance(h, dict):
                    history_dicts.append(h)
                elif hasattr(h, 'dict'):
                    history_dicts.append(h.dict())
                else:
                    # Fallback mapping
                    history_dicts.append({
                        'iteration': getattr(h, 'retry_attempt', 0), # Not exact but placeholder
                        'action': getattr(h, 'command', ''),
                        'success': getattr(h, 'exit_code', -1) == 0,
                        'stdout': getattr(h, 'stdout', ''),
                        'stderr': getattr(h, 'stderr', '')
                    })

        return self.build_full_context(
            objective=objective,
            iteration=iteration,
            state=current_state,
            learnings=learnings or {},
            history=history_dicts
        )
