import pytest
from pathlib import Path
from src.core.objective_parser import ObjectiveParser
from src.shared.models import ObjectiveSpec, ObjectiveConfig, SuccessModeEnum, LogLevelEnum

def test_parse_objective(tmp_path):
    content = """# Objective: nginx Performance Tuning

## Primary Goal
Reduce response time from 850ms to < 500ms

## Success Criteria
- Response time < 500ms
- Throughput >= 150 req/s

## Configuration
max_iterations: 15
max_tokens: 100000
tolerance: "5%"
command_timeout: 300
log_level: "INFO"
verbose: true

## Execution Strategy
Phase 1: Baseline & Analysis (30 min)
- Measure current state

## Dependencies
- depends_on: ["setup_nginx"]

## Pause & Resume
pause_on_iteration: 5
pause_after_error: true

## Success Mode
success_mode: "iterate_endless"

## Multiple Solutions
evaluate_alternatives: true

## Tags
tags: ["performance", "nginx"]
"""
    f = tmp_path / "nginx_optimization.md"
    f.write_text(content, encoding="utf-8")

    spec = ObjectiveParser.parse(f)

    assert spec.title == "nginx Performance Tuning"
    assert spec.primary_goal == "Reduce response time from 850ms to < 500ms"
    assert len(spec.success_criteria) == 2
    # assert spec.success_criteria[0].description == "Response time < 500ms" # Property description doesn't exist anymore in the model
    # We can check str() representation or specific fields
    assert str(spec.success_criteria[0]) == "Response time < 500ms"
    assert spec.configuration.max_iterations == 15
    assert spec.configuration.log_level == LogLevelEnum.INFO
    assert spec.configuration.success_mode == SuccessModeEnum.ITERATE_ENDLESS
    assert spec.configuration.pause_on_iteration == 5
    assert spec.dependencies == ["setup_nginx"]
    assert spec.tags == ["performance", "nginx"]
    assert spec.execution_strategy is not None
    assert "Phase 1: Baseline" in spec.execution_strategy

def test_parse_dependencies_complex(tmp_path):
    content = """# Objective: Complex Deps

## Primary Goal
Complex dependencies test

## Success Criteria
- Test criterion == 1

## Dependencies
- Phase 1: Database Optimization (depends_on: [])
- Phase 2: API Tuning (depends_on: [database_optimization])
"""
    f = tmp_path / "complex.md"
    f.write_text(content, encoding="utf-8")

    spec = ObjectiveParser.parse(f)

    # Depending on how the parser handles the complex text + regex fallback
    # The regex r'depends_on:\s*\[(.*?)\]' should find [] and [database_optimization]
    # So dependencies should contain 'database_optimization'

    assert "database_optimization" in spec.dependencies
