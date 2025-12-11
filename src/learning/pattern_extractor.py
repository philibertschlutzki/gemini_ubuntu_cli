from typing import List, Dict, Any
from src.shared.models import LearningEntry, ExecutionResult, ObjectiveSpec

class PatternExtractor:
    """Extracts successful patterns from execution history."""

    @staticmethod
    def extract_patterns(objective: ObjectiveSpec, history: List[ExecutionResult]) -> List[LearningEntry]:
        """
        Analyzes the execution history to identify successful command patterns.
        This is a heuristic-based extraction. In a more advanced version,
        LLM could be used to summarize the pattern.
        """
        patterns = []

        # Simple heuristic: If a command had exit_code 0, it's a potential success pattern
        # especially if it was part of a successful objective completion.

        for result in history:
            if result.exit_code == 0:
                # We can refine this to look for sequences or specific contexts
                entry = LearningEntry(
                    pattern_type="command_success",
                    context=f"Objective: {objective.title}",
                    successful_action=result.command,
                    outcome="Success (Exit Code 0)",
                    confidence=0.8 # Placeholder confidence
                )
                patterns.append(entry)

        return patterns

    @staticmethod
    def extract_failed_approaches(objective: ObjectiveSpec, history: List[ExecutionResult]) -> List[LearningEntry]:
        patterns = []
        for result in history:
            if result.exit_code != 0:
                entry = LearningEntry(
                    pattern_type="command_failure",
                    context=f"Objective: {objective.title}",
                    successful_action=result.command, # paradoxical naming in model, maybe should be 'action'
                    outcome=f"Failed (Exit Code {result.exit_code})",
                    confidence=0.9
                )
                patterns.append(entry)
        return patterns
