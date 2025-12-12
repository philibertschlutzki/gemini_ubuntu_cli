import pytest
from src.core.objective_parser import ObjectiveParser
from src.shared.models import SuccessCriterion, PercentageTolerance, AbsoluteTolerance, ObjectiveConfig

class TestObjectiveParser:

    def test_parse_simple_criteria(self):
        # INPUT: "Response time < 500ms (measured via: curl -w '%{time_total}')"
        input_str = "Response time < 500ms (measured via: curl -w '%{time_total}')"
        criterion = ObjectiveParser.parse_single_criterion(input_str)

        assert isinstance(criterion, SuccessCriterion)
        assert criterion.name == "Response time"
        assert criterion.target_value == 500
        assert criterion.unit == "ms"
        assert criterion.operator == "<"
        assert criterion.measurement_command == "curl -w '%{time_total}'"
        assert criterion.tolerance is None

    def test_parse_percentage_tolerance(self):
        # INPUT: "5%" -> PercentageTolerance(value=5)
        tol = ObjectiveParser.parse_tolerance("5%")
        assert isinstance(tol, PercentageTolerance)
        assert tol.value == 5.0

    def test_parse_absolute_tolerance(self):
        # INPUT: "100ms" -> AbsoluteTolerance(value="100ms")
        tol = ObjectiveParser.parse_tolerance("100ms")
        assert isinstance(tol, AbsoluteTolerance)
        assert tol.value == "100ms"

    def test_validate_valid_objective(self, tmp_path):
        content = """# Objective: Valid

## Primary Goal
Goal

## Success Criteria
- Time < 10ms

## Configuration
max_iterations: 10
max_tokens: 100
"""
        f = tmp_path / "valid.md"
        f.write_text(content, encoding="utf-8")

        spec = ObjectiveParser.parse(f)
        assert spec.title == "Valid"

    def test_validate_missing_fields(self, tmp_path):
        # Missing Primary Goal
        content = """# Objective: Invalid

## Success Criteria
- Time < 10ms
"""
        f = tmp_path / "invalid.md"
        f.write_text(content, encoding="utf-8")

        with pytest.raises(ValueError, match="Primary goal is missing"):
            ObjectiveParser.parse(f)

    def test_validate_invalid_iterations(self, tmp_path):
        content = """# Objective: Invalid Iterations

## Primary Goal
Goal

## Success Criteria
- Time < 10ms

## Configuration
max_iterations: 200
"""
        f = tmp_path / "invalid_iter.md"
        f.write_text(content, encoding="utf-8")

        with pytest.raises(ValueError, match="max_iterations must be between"):
            ObjectiveParser.parse(f)
