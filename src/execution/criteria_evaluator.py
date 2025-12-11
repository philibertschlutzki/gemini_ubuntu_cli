"""
Criteria Evaluator Module.
Evaluates success criteria using metrics, exact matching, or Gemini.
"""

import json
import re
import logging
from datetime import datetime
from typing import List, Dict, Any, Union
from src.ai.gemini_async import GeminiClient
from src.shared.models import SuccessCriterion, SystemState, ExecutionResult, ObjectiveSpec

logger = logging.getLogger(__name__)

class EvaluationResult:
    """Detailed evaluation result."""
    def __init__(self, overall_success: bool, criteria_results: List[Dict[str, Any]], timestamp: datetime):
        self.overall_success = overall_success
        self.criteria_results = criteria_results
        self.timestamp = timestamp

    def get(self, key, default=None):
        if key == 'overall_success':
            return self.overall_success
        return default

class CriteriaEvaluator:
    """Evaluates if objective success criteria are met."""

    def __init__(self, gemini_client: GeminiClient):
        self.gemini_client = gemini_client
        # Executor is needed if we run measurement commands.
        # Ideally, ObjectiveRunner passes execution results or we need an executor instance.
        # The prompt pseudocode says: `result = await self.executor.execute(...)`
        # But `CriteriaEvaluator` in `ObjectiveRunner` init was passed `gemini_client` only.
        # I'll rely on `ObjectiveRunner` to pass an executor if needed, OR instantiate one.
        # Since `ActionExecutor` is stateless (mostly), I can instantiate it here or pass it.
        # For now, I'll instantiate a local ActionExecutor if needed, or better,
        # allow passing it in evaluate or init.
        # I will modify __init__ to accept executor if possible, but sticking to signature used in ObjectiveRunner:
        # `CriteriaEvaluator(self.gemini_client)`
        # I will lazy-load ActionExecutor.
        self.executor = None

    async def evaluate_detailed(self,
                       criteria: List[SuccessCriterion],
                       current_state: Dict[str, Any],
                       execution_results: List[ExecutionResult]) -> EvaluationResult:
        """
        Evaluate success criteria with detailed reporting.
        Matches the pseudocode `evaluate` from Module 4 prompt.
        """
        if self.executor is None:
            from src.execution.action_executor import ActionExecutor
            self.executor = ActionExecutor()

        criterion_results = []

        for criterion in criteria:
            try:
                # Check if criterion has a dedicated measurement command in verification_args or description
                # The model definition in `models.py` has `verification_method` and `verification_args`.
                # verification_args might contain 'command', 'metric', 'threshold', 'operator'.

                # Adapting to the provided pseudocode which assumes `criterion.measurement_command`
                # I'll check `verification_args` for these fields.
                args = criterion.verification_args or {}
                measure_cmd = args.get('command')
                metric_name = args.get('metric')
                threshold = args.get('threshold')
                operator = args.get('operator', '==')
                tolerance = args.get('tolerance')
                is_natural_language = criterion.verification_method == 'gemini_eval'

                measured = None
                passed = False

                if measure_cmd:
                    # Execute measurement command
                    from src.execution.action_executor import ExecutionResult
                    # We create a simple action for measurement
                    # Using ActionExecutor.execute directly
                    result = await self.executor.execute(measure_cmd)
                    if result.exit_code == 0:
                        measured = self.parse_metric(result.stdout)
                    else:
                        raise ValueError(f"Measurement command failed: {result.stderr}")
                elif metric_name:
                    # Get from system state
                    # current_state is a dict
                    measured = current_state.get(metric_name)
                    # If metric is nested (e.g. memory_usage.percent), we might need to parse
                    if measured is None and '.' in metric_name:
                        parts = metric_name.split('.')
                        val = current_state
                        for p in parts:
                            if isinstance(val, dict):
                                val = val.get(p)
                            else:
                                val = None
                                break
                        measured = val

                # Evaluate
                if is_natural_language:
                    passed = await self.gemini_evaluate(criterion, measured if measured is not None else "N/A", current_state)
                    # For natural language, measured value might just be the state description
                else:
                    if measured is None:
                         # Try to parse from description if no args?
                         # For now, if metric missing, fail or fallback to Gemini
                         passed = await self.gemini_evaluate(criterion, "Metric not found", current_state)
                    else:
                        passed = self.compare_metric(
                            measured=measured,
                            target=threshold,
                            operator=operator,
                            tolerance=tolerance
                        )

                criterion_results.append({
                    'name': criterion.description,
                    'measured': measured,
                    'target': threshold,
                    'passed': passed,
                    'tolerance': tolerance
                })

                logger.info(f"Criterion '{criterion.description}': {measured} {'✓' if passed else '✗'}")

            except Exception as e:
                logger.error(f"Failed to evaluate '{criterion.description}': {str(e)}")
                criterion_results.append({
                    'name': criterion.description,
                    'passed': False,
                    'error': str(e)
                })

        # Overall evaluation
        all_passed = all(c['passed'] for c in criterion_results if 'error' not in c) and len(criterion_results) > 0

        # If any error, we might consider it not passed
        if any('error' in c for c in criterion_results):
            all_passed = False

        return EvaluationResult(
            overall_success=all_passed,
            criteria_results=criterion_results,
            timestamp=datetime.now()
        )

    def parse_metric(self, output: str) -> float:
        """Extract numeric metric from command output"""
        output = output.strip()

        # Try special boolean patterns
        if output.lower() == 'true': return 1.0
        if output.lower() == 'false': return 0.0

        # Try to find a number
        # Matches: 123, 12.34, -5
        numbers = re.findall(r'[-+]?\d*\.?\d+', output)
        if numbers:
            # Return the last number found (common in unix commands like 'ping') or first?
            # Prompt says "find a number". Usually first or exact match.
            return float(numbers[0])

        raise ValueError(f"Could not parse metric from: {output}")

    def compare_metric(self, measured, target, operator, tolerance=None) -> bool:
        """Compare measured value against target with tolerance"""
        try:
            m_val = float(measured)
            t_val = float(target) if target is not None else 0.0
        except (ValueError, TypeError):
            # If not numbers, do string comparison
            return str(measured) == str(target)

        # Apply tolerance
        if tolerance:
            if isinstance(tolerance, str) and '%' in tolerance:
                tol_val = float(tolerance.strip('%')) / 100.0
                lower = t_val * (1 - tol_val)
                upper = t_val * (1 + tol_val)
            else:
                tol_val = float(tolerance)
                lower = t_val - tol_val
                upper = t_val + tol_val
        else:
            lower = t_val
            upper = t_val

        if operator == '<':
            return m_val < upper # Strict? Prompt says 'measured < upper' for tolerance
        elif operator == '<=':
            return m_val <= upper
        elif operator == '>':
            return m_val > lower
        elif operator == '>=':
            return m_val >= lower
        elif operator == '==':
            if tolerance:
                return lower <= m_val <= upper
            return m_val == t_val
        elif operator == '!=':
            return not (lower <= m_val <= upper)
        else:
            raise ValueError(f"Unknown operator: {operator}")

    async def gemini_evaluate(self, criterion: SuccessCriterion, measured, current_state) -> bool:
        """Use Gemini to evaluate natural language criterion"""

        prompt = f"""
        Criterion: {criterion.description}
        Measured Value: {measured}
        Current System State: {json.dumps(current_state, default=str)[:1000]}...

        Is this criterion satisfied? Answer ONLY with YES or NO.
        """

        response = await self.gemini_client.generate_text(prompt)
        return 'YES' in response.upper()

    # Compatibility method for old code if needed
    async def evaluate(self, criteria, current_state, tolerance=None) -> bool:
        # Wrapper to match ObjectiveRunner calling convention if it passes list of criteria
        # ObjectiveRunner calls: evaluate(criteria=..., current_state=..., tolerance=...)
        # But my new evaluate_detailed signature is different.
        # I updated ObjectiveRunner to call evaluate_detailed.
        # But if old code calls evaluate, I should support it or just alias.
        # Wait, ObjectiveRunner calls `evaluate_detailed` in my implementation.
        # But `criteria_evaluator.py` previously had `evaluate`.
        pass
