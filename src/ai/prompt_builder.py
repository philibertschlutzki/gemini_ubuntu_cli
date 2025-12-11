import json
from typing import List, Optional, Any
from src.shared.models import ObjectiveSpec, SystemState, ActionPlan

# Dummy Learnings class if not present in models, or update imports
# Assuming SystemSnapshot is SystemState in models.py
# Assuming Learnings is dict or list of dicts for now as it's not in models.py provided earlier

class PromptBuilder:
    """Builds prompts for Gemini."""

    @staticmethod
    def build_plan_prompt(
        objective: ObjectiveSpec,
        snapshot: SystemState,
        iteration: int,
        history: List[str],
        learnings: Optional[Any] = None
    ) -> str:

        system_context = snapshot.model_dump_json(indent=2)
        history_text = "\n".join(history[-5:]) if history else "No previous actions."

        learnings_text = ""
        # Assuming learnings is now handled via PromptOptimizer injection outside or passed as simple dict
        if learnings:
             # Just dump it if it's a dict/list
             learnings_text = f"\nLEARNINGS:\n{json.dumps(learnings, indent=2)}\n"

        prompt = f"""
You are an autonomous Ubuntu system administrator.
Your goal is to achieve the following objective:

OBJECTIVE:
{objective.primary_goal}

SUCCESS CRITERIA:
{json.dumps([c.model_dump() for c in objective.success_criteria], indent=2)}
{learnings_text}

CURRENT SYSTEM STATE:
{system_context}

HISTORY (Last 5 actions):
{history_text}

ITERATION: {iteration} / {objective.configuration.max_iterations}

TASK:
Analyze the current state and history. Generate a plan to move closer to the objective.
If the objective is met, verify it.

OUTPUT FORMAT:
You must respond with a strict JSON object following this schema:
{{
  "thoughts": "Reasoning behind the plan...",
  "commands": ["command1", "command2"],
  "estimated_success_probability": 0.8,
  "validity": "OK"
}}

Do not wrap the JSON in markdown code blocks. Just the JSON string.
"""
        return prompt

    @staticmethod
    def build_evaluation_prompt(objective: ObjectiveSpec, snapshot: SystemState) -> str:
        prompt = f"""
You are an evaluator.
Objective: {objective.primary_goal}
Criteria: {json.dumps([c.model_dump() for c in objective.success_criteria])}

Current State:
{snapshot.model_dump_json(indent=2)}

Evaluate if the success criteria are met.
Return JSON:
{{
    "met": boolean,
    "details": "Explanation..."
}}
"""
        return prompt
