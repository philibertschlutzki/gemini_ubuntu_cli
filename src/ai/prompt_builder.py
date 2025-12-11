import json
from typing import List, Optional, Any
from src.shared.models import ObjectiveSpec, SystemSnapshot, ActionPlan, Learnings

class PromptBuilder:
    """Builds prompts for Gemini."""

    @staticmethod
    def build_plan_prompt(
        objective: ObjectiveSpec,
        snapshot: SystemSnapshot,
        iteration: int,
        history: List[str],
        learnings: Optional[Learnings] = None
    ) -> str:

        system_context = json.dumps(snapshot.data, indent=2)
        history_text = "\n".join(history[-5:]) if history else "No previous actions."

        learnings_text = ""
        if learnings:
            success_pats = json.dumps(learnings.successful_patterns[:5], indent=2) if learnings.successful_patterns else "None"
            failed_apps = json.dumps(learnings.failed_approaches[:3], indent=2) if learnings.failed_approaches else "None"

            learnings_text = f"""
SUCCESS PATTERNS (from memory):
{success_pats}

FAILED APPROACHES (avoid these):
{failed_apps}
"""

        prompt = f"""
You are an autonomous Ubuntu system administrator.
Your goal is to achieve the following objective:

OBJECTIVE:
{objective.primary_goal}

SUCCESS CRITERIA:
{json.dumps(objective.success_criteria, indent=2)}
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
    def build_evaluation_prompt(objective: ObjectiveSpec, snapshot: SystemSnapshot) -> str:
        prompt = f"""
You are an evaluator.
Objective: {objective.primary_goal}
Criteria: {json.dumps(objective.success_criteria)}

Current State:
{json.dumps(snapshot.data, indent=2)}

Evaluate if the success criteria are met.
Return JSON:
{{
    "met": boolean,
    "details": "Explanation..."
}}
"""
        return prompt
