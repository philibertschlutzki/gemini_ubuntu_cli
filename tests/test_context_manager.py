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
        # Mock LearningsStore
        class MockLearningsStore:
            def get_relevant_patterns(self, objective_goal):
                return {}

        cm = ContextManager(learnings_store=MockLearningsStore())

        current_state = {
            "metrics": [],
            "services": {}
        }
        history = [
            {"action": "ls", "stdout": "file.txt", "exit_code": 0, "iteration": 1}
        ]

        prompt = cm.build_context(sample_objective, 1, current_state, history)

        # Check if key sections are present
        assert "Objective:" in prompt
        assert "Do test" in prompt
        assert "SUCCESS PATTERNS" in prompt
        assert "Current System State" in prompt
        assert "EXECUTION HISTORY" in prompt
        assert "file.txt" in prompt

    def test_json_response_format_instruction(self, sample_objective):
        # Mock LearningsStore
        class MockLearningsStore:
            def get_relevant_patterns(self, objective_goal):
                return {}

        cm = ContextManager(learnings_store=MockLearningsStore())
        prompt = cm.build_context(sample_objective, 1, {}, [])
        assert "Format your response as JSON" in prompt
        assert "next_action" in prompt
        assert "explanation" in prompt
