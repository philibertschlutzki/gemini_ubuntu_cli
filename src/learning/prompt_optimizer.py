from typing import Dict, Any

class PromptOptimizer:
    def __init__(self, learnings_store):
        self.learnings_store = learnings_store

    def optimize_prompt_with_learnings(self,
                                       base_prompt: str,
                                       objective_context: str) -> str:
        """Bereichere Prompt mit Learnings"""

        learnings = self.learnings_store.get_relevant_patterns(objective_context)

        if learnings['successful_patterns']:
            patterns_section = "\n\nSUCCESSFUL PATTERNS (apply these):\n"

            for i, pattern in enumerate(learnings['successful_patterns'], 1):
                patterns_section += f"{i}. {pattern['pattern']}\n"
                patterns_section += f"   Success Rate: {pattern.get('success_rate', 0)*100:.0f}%\n"

            base_prompt += patterns_section

        return base_prompt
