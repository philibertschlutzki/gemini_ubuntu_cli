from typing import List
from src.shared.models import LearningEntry, ObjectiveSpec

class PromptOptimizer:
    """Optimizes prompts based on past learnings."""

    @staticmethod
    def enrich_prompt(base_prompt: str, learnings: List[LearningEntry], objective: ObjectiveSpec) -> str:
        """
        Injects relevant learnings into the prompt to guide the LLM.
        """
        if not learnings:
            return base_prompt

        # Format learnings into a string
        successful_patterns = [l for l in learnings if l.pattern_type == "command_success"]
        failed_patterns = [l for l in learnings if l.pattern_type == "command_failure"]

        optimization_text = "\n\n### LEARNINGS FROM PAST EXECUTIONS\n"

        if successful_patterns:
            optimization_text += "**Successful Patterns:**\n"
            # Take top 5 recent unique patterns
            seen = set()
            count = 0
            for p in successful_patterns:
                if p.successful_action not in seen:
                    optimization_text += f"- Action: `{p.successful_action}` worked for {p.context}\n"
                    seen.add(p.successful_action)
                    count += 1
                    if count >= 5: break
            optimization_text += "\n"

        if failed_patterns:
            optimization_text += "**Failed Approaches (Avoid these):**\n"
            seen = set()
            count = 0
            for p in failed_patterns:
                if p.successful_action not in seen:
                    optimization_text += f"- Action: `{p.successful_action}` failed with {p.outcome}\n"
                    seen.add(p.successful_action)
                    count += 1
                    if count >= 3: break

        return base_prompt + optimization_text
