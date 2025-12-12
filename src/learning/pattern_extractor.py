from typing import List, Dict, Any
from src.shared.models import LearningEntry, ExecutionResult, ObjectiveSpec

class PatternExtractor:
    """Extracts successful patterns from execution history."""

    @staticmethod
    def extract_patterns(objective: ObjectiveSpec, history: List[ExecutionResult]) -> List[LearningEntry]:
        """
        Analyzes the execution history to identify successful command patterns.
        """
        patterns = []

        # Simple heuristic: If a command had exit_code 0, it's a potential success pattern
        for result in history:
            if result.exit_code == 0:
                # We use the command as the 'pattern' for now.
                # In a real scenario, we might want to abstract this (e.g. "Install package").
                # But for exact reproducibility, the command is best.
                entry = LearningEntry(
                    pattern_type="command_success",
                    context=f"Objective: {objective.title}",
                    successful_action=result.command,
                    outcome="Success (Exit Code 0)",
                    confidence=0.8
                )
                # We can also add a 'pattern' field if we want a human readable description,
                # but LearningEntry model might not have it.
                # We return LearningEntry objects.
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
                    successful_action=result.command,
                    outcome=f"Failed (Exit Code {result.exit_code})",
                    confidence=0.9
                )
                patterns.append(entry)
        return patterns
