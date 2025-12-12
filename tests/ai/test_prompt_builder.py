import pytest
from src.ai.prompt_builder import PromptBuilder
from src.shared.models import ObjectiveSpec, ObjectiveConfig, SystemState, SuccessCriterion

@pytest.fixture
def prompt_builder():
    return PromptBuilder()

@pytest.fixture
def objective_spec():
    config = ObjectiveConfig(max_iterations=5, max_tokens=1000)
    return ObjectiveSpec(
        title="Test Objective",
        primary_goal="Fix the bug",
        success_criteria=[],
        configuration=config
    )

def test_format_top_5_patterns(prompt_builder):
    learnings = {
        "successful_patterns": [
            {"pattern": "p1", "success_rate": 0.9},
            {"pattern": "p2", "success_rate": 0.8}
        ]
    }
    result = prompt_builder.format_top_5_patterns(learnings)
    assert "1. p1" in result
    assert "90%" in result
    assert "2. p2" in result

def test_build_full_context(prompt_builder, objective_spec):
    state = SystemState()
    learnings = {}
    history = [{"iteration": 1, "action": "ls", "success": True, "stdout": "file.txt"}]

    context = prompt_builder.build_full_context(
        objective=objective_spec,
        iteration=2,
        state=state,
        learnings=learnings,
        history=history
    )

    assert "Objective: Fix the bug" in context
    assert "Step 1: ✅ ls" in context
    assert "Current System State:" in context
    assert "Max iterations remaining: 4" in context
