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
                    iteration: int, learnings: Dict[str, Any], history: List[ExecutionResult]) -> str:
        """
        Builds the prompt for the current iteration.
        """

        successful_patterns = self._format_learnings(learnings.get('successful', []))
        failed_approaches = self._format_learnings(learnings.get('failed', []))

        criteria_str = self._format_criteria(objective.success_criteria)
        state_str = self._format_state(current_state)
        history_str = self._format_history(history)

        return f"""
You are an autonomous system administrator executing an objective.

OBJECTIVE:
{objective.primary_goal}

SUCCESS CRITERIA:
{criteria_str}

CURRENT SYSTEM STATE:
{state_str}

ITERATION: {iteration}/{objective.configuration.max_iterations}

HISTORY OF PREVIOUS ACTIONS (This Run):
{history_str}

SUCCESSFUL PATTERNS TO APPLY (From Memory):
{successful_patterns}

FAILED APPROACHES TO AVOID (From Memory):
{failed_approaches}

TASK: Generate the next action plan to achieve the objective.
You have full sudo/root access.

Provide your response in JSON format:
{{
  "reasoning": "Analysis of the situation and why these commands are chosen.",
  "actions": [
    {{
      "command": "shell command to execute",
      "description": "what this does",
      "critical": false
    }}
  ]
}}
"""

    def _format_criteria(self, criteria: List[SuccessCriterion]) -> str:
        return "\n".join([f"- {c.description}" for c in criteria])

    def _format_state(self, state: Union[SystemState, Dict[str, Any]]) -> str:
        # Simplify state for prompt
        # State can be a Dict if it came from model_dump
        if isinstance(state, dict):
            cpu = state.get('cpu_usage', '?')
            mem = state.get('memory_usage', {}).get('percent', '?')
            disk = state.get('disk_usage', {}).get('percent', '?')
            uptime = state.get('uptime', '')
            procs = state.get('process_list_summary', '')
        else:
            cpu = state.cpu_usage
            mem = state.memory_usage.get('percent', '?')
            disk = state.disk_usage.get('percent', '?')
            uptime = state.uptime
            procs = state.process_list_summary

        return f"""
CPU: {cpu}%
Memory: {mem}%
Disk: {disk}%
Uptime: {uptime}
Process Summary: {procs}
        """

    def _format_learnings(self, learnings: List[Any]) -> str:
        if not learnings:
            return "None"
        return "\n".join([str(l) for l in learnings])

    def _format_history(self, history: List[ExecutionResult]) -> str:
        if not history:
            return "No actions taken yet."

        lines = []
        for i, res in enumerate(history[-5:]): # Last 5 actions
            lines.append(f"Action {i+1}: {res.command}")
            lines.append(f"Exit Code: {res.exit_code}")
            lines.append(f"Output: {res.stdout[:200]}..." if len(res.stdout) > 200 else f"Output: {res.stdout}")
            if res.stderr:
                 lines.append(f"Error: {res.stderr[:200]}...")
            lines.append("---")
        return "\n".join(lines)
