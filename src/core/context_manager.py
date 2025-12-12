"""
Context Manager Module.
Builds the prompt context for Gemini.
"""

from src.shared.models import ObjectiveSpec, SystemState, SuccessCriterion, ExecutionResult
from typing import Dict, List, Any, Union
import json

class ContextManager:
    """Manages the context window and prompt building."""

    def build_prompt(self, objective: ObjectiveSpec, current_state: Dict[str, Any],
                    iteration: int, history: List[ExecutionResult], learnings: Dict[str, Any] = None) -> str:
        """Baue einen optimierten Gemini-Prompt mit Learnings"""

        # Basis-Info
        prompt = f"""You are an autonomous system administrator executing an objective.

OBJECTIVE: {objective.primary_goal}

CURRENT ITERATION: {iteration}/{objective.configuration.max_iterations}

SYSTEM STATE (Before):
{json.dumps(current_state, indent=2, default=str)}

SUCCESS CRITERIA TO ACHIEVE:
"""

        # Success Criteria
        for criterion in objective.success_criteria:
            prompt += f"- {criterion}\n"

        # SUCCESS PATTERNS (aus Learnings)
        if learnings and learnings.get('successful_patterns'):
            prompt += f"\n\nSUCCESSFUL PATTERNS (from {len(learnings['successful_patterns'])} past successes):\n"
            for i, pattern in enumerate(learnings['successful_patterns'][:5], 1):
                prompt += f"{i}. {pattern['pattern']}\n"
                prompt += f"   Success Rate: {pattern['success_rate']*100:.0f}%\n"
                prompt += f"   Contexts: {', '.join(pattern['contexts'])}\n\n"

        # FAILED APPROACHES (zu vermeiden)
        if learnings and learnings.get('failed_approaches'):
            prompt += f"\n\nAPPROACHES TO AVOID (failed {len(learnings['failed_approaches'])} times):\n"
            for approach in learnings['failed_approaches'][:3]:
                prompt += f"- {approach['approach']}\n"
                prompt += f"  Why: {approach['recommendation']}\n\n"

        # PREVIOUS ACTIONS
        if history:
            prompt += f"\n\nPREVIOUS ACTIONS (last 3 iterations):\n"
            for action in history[-3:]:
                prompt += f"- {action.command}: {action.exit_code}\n" # Using exit_code as result proxy as per model

        # CONSTRAINTS
        prompt += f"""

CONSTRAINTS:
- You have FULL SYSTEM ACCESS (sudo, root)
- Max iterations remaining: {objective.configuration.max_iterations - iteration + 1}
- Tolerance for success criteria: {objective.configuration.tolerance}
- Command timeout: {objective.configuration.command_timeout}s
- Max retries per command: {objective.configuration.max_retries}

TASK:
Generate the next action plan to achieve the objective.
Format your response as JSON:
{{
    "analysis": "Your analysis of current state",
    "next_actions": [
        {{
            "command": "bash command to execute",
            "expected_output": "what should happen",
            "reasoning": "why this helps achieve criteria"
        }}
    ],
    "predicted_outcome": "What will this achieve?"
}}
"""

        return prompt
