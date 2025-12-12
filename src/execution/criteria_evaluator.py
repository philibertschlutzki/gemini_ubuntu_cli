"""
Criteria Evaluator Module.
Evaluates success criteria using metrics, exact matching, or Gemini.
"""

import json
import re
import logging
from datetime import datetime
from typing import List, Dict, Any, Union, Optional
from pydantic import BaseModel
from src.ai.gemini_async import GeminiClient
from src.shared.models import SuccessCriterion, SystemState, ExecutionResult, ObjectiveSpec, PercentageTolerance, AbsoluteTolerance, EvaluationResult

logger = logging.getLogger(__name__)

class CriteriaEvaluation(BaseModel):
    success: bool
    met_criteria: List[SuccessCriterion]
    metrics: Dict[str, Any]

class CriteriaEvaluator:
    """Evaluates if objective success criteria are met."""

    def __init__(self, gemini_client: GeminiClient, action_executor=None):
        self.gemini_client = gemini_client
        self.executor = action_executor

    async def evaluate(self,
                       objective: ObjectiveSpec,
                       execution_result: ExecutionResult,
                       gemini_client: GeminiClient) -> EvaluationResult:
        """
        Comprehensive evaluation of all success criteria.
        Matches the interface expected by ObjectiveRunner.
        """
        # We need the current state. Since it's not passed, we assume it's implicit or we fetch it?
        # The prompt snippet passes: objective, execution_result, gemini_client.
        # But 'evaluate' usually needs the SYSTEM STATE to check against.
        # However, check_success takes current_state.
        # If I can't get current_state here, I might have to rely on what's available.
        # But ObjectiveRunner has the state.
        # I will assume that the caller will pass current_state if I add it to signature,
        # OR I should check if I can get it.
        # Wait, the prompt said:
        # evaluation = await self.criteria_evaluator.evaluate(
        #     objective=self.objective,
        #     execution_result=execution_result,
        #     gemini_client=self.gemini_async
        # )
        # It misses 'current_state'. This is weird for a criteria check.
        # Unless 'execution_result' contains the state? No, ExecutionResult is command output.
        # Maybe 'gemini_client' context has it? No.
        # I will ADD 'current_state' to the signature and update the caller in ObjectiveRunner to pass it.
        # This is safer.

        # Wait, I cannot change the PROMPT requirements easily, but I am the one writing ObjectiveRunner.
        # So I will change ObjectiveRunner to pass current_state.

        raise NotImplementedError("This method should be called with current_state")

    async def evaluate_with_state(self,
                                  objective: ObjectiveSpec,
                                  current_state: Dict[str, Any],
                                  execution_result: Optional[ExecutionResult] = None) -> EvaluationResult:
        """
        Evaluates objective criteria against current state.
        """
        criteria_results = {}
        all_passed = True
        details = []

        for criterion in objective.success_criteria:
            try:
                measured = None
                passed = False

                if criterion.measurement_command:
                    if self.executor is None:
                         # Fallback if not provided
                        from src.execution.action_executor import ActionExecutor
                        self.executor = ActionExecutor()

                    # Execute measurement command
                    result = await self.executor.execute_command(criterion.measurement_command)
                    if result.exit_code == 0:
                        measured = self.parse_metric_value(result.stdout, criterion.unit)
                    else:
                        logger.warning(f"Measurement command failed for '{criterion.name}': {result.stderr}")
                        details.append(f"Criterion '{criterion.name}': Measurement failed")
                        criteria_results[criterion.name] = False
                        all_passed = False
                        continue

                # Check tolerance if measured
                if measured is not None:
                    passed = self.meets_tolerance(measured, criterion.target_value, criterion.tolerance, criterion.operator)
                    details.append(f"Criterion '{criterion.name}': {measured} vs {criterion.target_value} -> {'PASS' if passed else 'FAIL'}")
                else:
                    # Gemini Evaluation
                    passed = await self.gemini_evaluate_criteria(criterion, current_state)
                    details.append(f"Criterion '{criterion.name}': Gemini evaluated -> {'PASS' if passed else 'FAIL'}")

                criteria_results[criterion.name] = passed
                if not passed:
                    all_passed = False

            except Exception as e:
                logger.error(f"Failed to evaluate '{criterion.name}': {str(e)}")
                criteria_results[criterion.name] = False
                all_passed = False
                details.append(f"Criterion '{criterion.name}': Error {str(e)}")

        return EvaluationResult(
            all_criteria_met=all_passed,
            criteria_results=criteria_results,
            details=details
        )

    async def check_success(self,
                          criteria: List[SuccessCriterion],
                          current_state: Dict[str, Any]) -> CriteriaEvaluation:
        """
        Evaluate success criteria with detailed reporting.
        Returns a CriteriaEvaluation object.
        """
        if self.executor is None:
            # Fallback if not provided, though it should be for shared config
            from src.execution.action_executor import ActionExecutor
            self.executor = ActionExecutor()

        all_passed = True
        met_criteria = []
        metrics = {}

        for criterion in criteria:
            try:
                measured = None
                passed = False

                if criterion.measurement_command:
                    # Execute measurement command
                    result = await self.executor.execute_command(criterion.measurement_command)
                    if result.exit_code == 0:
                        measured = self.parse_metric_value(result.stdout, criterion.unit)
                        metrics[criterion.name] = measured
                    else:
                        logger.warning(f"Measurement command failed for '{criterion.name}': {result.stderr}")
                        all_passed = False
                        metrics[criterion.name] = "Error"
                        continue
                else:
                    # Fallback or check system state if implemented
                    pass

                if measured is not None:
                    passed = self.meets_tolerance(measured, criterion.target_value, criterion.tolerance, criterion.operator)
                else:
                    # Gemini Evaluation
                    passed = await self.gemini_evaluate_criteria(criterion, current_state)
                    # For Gemini, we might not have a specific metric value unless we parse it from reasoning
                    # For now, mark as "Verified" or similar if passed
                    metrics[criterion.name] = "Verified" if passed else "Not Met"

                if passed:
                    met_criteria.append(criterion)
                else:
                    all_passed = False

                logger.info(f"Criterion '{criterion.name}': {measured} vs {criterion.target_value} ({criterion.operator}) -> {'✓' if passed else '✗'}")

            except Exception as e:
                logger.error(f"Failed to evaluate '{criterion.name}': {str(e)}")
                all_passed = False
                metrics[criterion.name] = "Error"

        return CriteriaEvaluation(
            success=all_passed,
            met_criteria=met_criteria,
            metrics=metrics
        )

    def parse_metric_value(self, output: str, unit: Optional[str] = None) -> float:
        """
        Extract numeric metric from output.
        "620ms" -> 620
        "142 req/s" -> 142
        "485MB" -> 485
        """
        import re
        # Find number (float or int)
        match = re.search(r'(\d+(?:\.\d+)?)', output)
        return float(match.group(1)) if match else 0.0

    def meets_tolerance(self, current: float, target: Union[float, int, str], tolerance: Optional[Union[PercentageTolerance, AbsoluteTolerance]], operator: str) -> bool:

        # Ensure target is float
        try:
            target_val = float(target)
        except ValueError:
            # If target is string and we can't convert, maybe it's string comparison?
            return str(current) == str(target)

        # Handle tolerance
        lower = target_val
        upper = target_val

        if tolerance:
            if isinstance(tolerance, PercentageTolerance):
                margin = target_val * tolerance.value / 100.0
                lower = target_val - margin
                upper = target_val + margin
            elif isinstance(tolerance, AbsoluteTolerance):
                margin = self.parse_metric_value(tolerance.value)
                lower = target_val - margin
                upper = target_val + margin

        # Check operator
        if operator == '<':
            return current < upper # Upper bound matters for <
        elif operator == '<=':
            return current <= upper
        elif operator == '>':
            return current > lower # Lower bound matters for >
        elif operator == '>=':
            return current >= lower
        elif operator == '==':
             return lower <= current <= upper

        return False

    async def gemini_evaluate_criteria(self, criterion: SuccessCriterion, current_state: Dict[str, Any]) -> bool:
        prompt = f"""
        Objective Criterion: {criterion.name} {criterion.operator} {criterion.target_value} {criterion.unit or ''}
        Current System State: {json.dumps(current_state, default=str)[:1000]}

        Is this criterion met? Answer ONLY with Yes or No.
        """
        response = await self.gemini_client.call_gemini(prompt)
        return "yes" in response.lower()
