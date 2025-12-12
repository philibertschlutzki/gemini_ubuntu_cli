import pytest
from src.core.context_manager import ContextManager
from src.shared.models import ObjectiveSpec, ObjectiveConfig, SuccessCriterion

class TestContextManager:

    @pytest.fixture
    def sample_objective(self):
        return ObjectiveSpec(
            title="Test",
            primary_goal="Do test",
            success_criteria=[
                SuccessCriterion(name="A", operator="<", target_value=10)
            ],
            configuration=ObjectiveConfig(),
            original_file_path="test.md"
        )

    def test_build_full_context_structure(self, sample_objective):
        cm = ContextManager()
        current_state = {
            "metrics": [],
            "services": {}
        }
        history = [
            {"action": "ls", "output": "file.txt", "exit_code": 0}
        ]
        learnings = {}

        prompt = cm.build_full_context(sample_objective, 1, current_state, learnings, history)

        # Check if key sections are present
        assert "Objective:" in prompt
        assert "Do test" in prompt
        assert "SUCCESS PATTERNS" in prompt
        assert "Current System State" in prompt
        assert "EXECUTION HISTORY" in prompt
        # In build_full_context implementation, format_history is called with history.
        # format_history implementation:
        # result += f"Step {entry.get('iteration')}: {status} {entry.get('action')}\n"
        # result += f"   Result: {str(entry.get('stdout', '')).strip()[:200]}...\n"

        # My history dict used key 'output' instead of 'stdout' in the test case.
        # This caused the assertion failure.

        # But wait, looking at my failed test case:
        # history = [{"action": "ls", "output": "file.txt", "exit_code": 0}]
        # The test failed because "file.txt" was not in prompt.
        # The prompt formatter uses 'stdout' key, not 'output'.

        # I should correct the test data to match what the code expects.

        history_corrected = [
            {"action": "ls", "stdout": "file.txt", "exit_code": 0, "iteration": 1}
        ]
        prompt = cm.build_full_context(sample_objective, 1, current_state, learnings, history_corrected)
        assert "file.txt" in prompt

    def test_json_response_format_instruction(self, sample_objective):
        cm = ContextManager()
        prompt = cm.build_full_context(sample_objective, 1, {}, {})
        assert "Format your response as JSON" in prompt
        assert "next_action" in prompt
        assert "explanation" in prompt
