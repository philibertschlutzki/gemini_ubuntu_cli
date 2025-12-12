import pytest
import os
from src.core.objective_parser import ObjectiveParser
from src.shared.models import ObjectiveSpec, SuccessCriterion, ObjectiveConfig, Phase

class TestObjectiveParser:

    @pytest.fixture
    def sample_markdown_path(self, tmp_path):
        content = """# Objective: Test Objective

## Primary Goal
Execute a test plan.

## Success Criteria
- Response time < 500ms (measured via: curl -w '%{time_total}' google.com)
- CPU Usage <= 50%

## Configuration
max_iterations: 10
max_tokens: 1000

## Dependencies
- dep1
- dep2

## Execution Strategy
Phase 1: Setup
- Install tools
- Verify config

Phase 2: Execution
- Run process
"""
        p = tmp_path / "test_objective.md"
        p.write_text(content)
        return str(p)

    def test_parse_valid_markdown(self, sample_markdown_path):
        obj = ObjectiveParser.parse(sample_markdown_path)

        assert isinstance(obj, ObjectiveSpec)
        assert obj.title == "Test Objective"
        assert obj.primary_goal == "Execute a test plan."

        # Check Success Criteria
        assert len(obj.success_criteria) == 2
        assert obj.success_criteria[0].name == "Response time"
        assert obj.success_criteria[0].target_value == 500.0
        assert obj.success_criteria[0].unit == "ms"
        assert obj.success_criteria[0].measurement_command == "curl -w '%{time_total}' google.com"

        assert obj.success_criteria[1].name == "CPU Usage"
        assert obj.success_criteria[1].target_value == 50.0
        assert obj.success_criteria[1].unit == "%"

        # Check Configuration
        assert obj.configuration.max_iterations == 10
        assert obj.configuration.max_tokens == 1000

        # Check Dependencies
        assert obj.dependencies == ["dep1", "dep2"]

        # Check Phases
        assert len(obj.phases) == 2
        assert obj.phases[0].name == "Setup"
        assert len(obj.phases[0].steps) == 2
        assert obj.phases[1].name == "Execution"

    def test_parse_invalid_config(self, tmp_path):
        content = """# Objective: Invalid Config
## Primary Goal
Fail
## Success Criteria
- something < 10
## Configuration
max_iterations: 100000
max_tokens: -1
"""
        # Note: validate_objective in ObjectiveParser explicitly checks for ranges and raises ValueError
        p = tmp_path / "invalid_objective.md"
        p.write_text(content)

        with pytest.raises(ValueError) as excinfo:
            ObjectiveParser.parse(str(p))
        assert "max_iterations" in str(excinfo.value) or "max_tokens" in str(excinfo.value)

    def test_missing_required_sections(self, tmp_path):
        content = """# Objective: Missing Sections
"""
        p = tmp_path / "missing.md"
        p.write_text(content)

        with pytest.raises(ValueError):
            ObjectiveParser.parse(str(p))

    def test_parse_single_criterion(self):
        c1 = ObjectiveParser.parse_single_criterion("Memory < 512MB")
        assert c1.name == "Memory"
        assert c1.operator == "<"
        assert c1.target_value == 512.0
        assert c1.unit == "MB"

        c2 = ObjectiveParser.parse_single_criterion("Uptime >= 99.9 %")
        assert c2.name == "Uptime"
        assert c2.operator == ">="
        assert c2.target_value == 99.9
        assert c2.unit == "%"

        c3 = ObjectiveParser.parse_single_criterion("Status == active (measured via: systemctl status)")
        assert c3.name == "Status"
        assert c3.operator == "=="
        assert c3.target_value == "active"
        assert c3.measurement_command == "systemctl status"
