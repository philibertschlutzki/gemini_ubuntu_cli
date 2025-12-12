import pytest
from unittest.mock import AsyncMock, MagicMock
from src.execution.criteria_evaluator import CriteriaEvaluator
from src.shared.models import SuccessCriterion, PercentageTolerance, AbsoluteTolerance

class TestCriteriaEvaluator:

    @pytest.fixture
    def evaluator(self):
        gemini = AsyncMock()
        gemini.call_gemini.return_value = "Yes"
        return CriteriaEvaluator(gemini)

    def test_parse_metric_values(self, evaluator):
        assert evaluator.parse_metric_value("620ms") == 620.0
        assert evaluator.parse_metric_value("142 req/s") == 142.0
        assert evaluator.parse_metric_value("Total: 485MB") == 485.0
        assert evaluator.parse_metric_value("No number") == 0.0

    def test_percentage_tolerance(self, evaluator):
        # Target 100, Tolerance 5% -> [95, 105]
        tol = PercentageTolerance(value=5)

        # operator ==
        assert evaluator.meets_tolerance(100, 100, tol, "==")
        assert evaluator.meets_tolerance(96, 100, tol, "==")
        assert evaluator.meets_tolerance(105, 100, tol, "==")
        assert not evaluator.meets_tolerance(106, 100, tol, "==")

    def test_absolute_tolerance(self, evaluator):
        # Target 500, Tolerance 10 -> [490, 510]
        tol = AbsoluteTolerance(value="10ms")

        # operator ==
        assert evaluator.meets_tolerance(500, 500, tol, "==")
        assert evaluator.meets_tolerance(505, 500, tol, "==")
        assert not evaluator.meets_tolerance(511, 500, tol, "==")

    @pytest.mark.asyncio
    async def test_gemini_evaluation(self, evaluator):
        criterion = SuccessCriterion(name="Service running", target_value="active", operator="==")
        result = await evaluator.gemini_evaluate_criteria(criterion, {})
        assert result is True
        evaluator.gemini_client.call_gemini.assert_called_once()
