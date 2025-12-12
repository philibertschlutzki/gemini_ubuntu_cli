import pytest
from unittest.mock import MagicMock, AsyncMock, patch
from src.core.objective_runner import ObjectiveRunner
from src.shared.models import ObjectiveSpec, ObjectiveConfig, SuccessCriterion

class TestObjectiveRunner:

    @pytest.fixture
    def mock_objective(self):
        return ObjectiveSpec(
            title="Integration Test",
            primary_goal="Run loop",
            success_criteria=[SuccessCriterion(name="Test", operator="==", target_value="pass")],
            configuration=ObjectiveConfig(max_iterations=2),
            original_file_path="test.md"
        )

    @pytest.fixture
    def mock_settings(self):
        settings = MagicMock()
        settings.RUNS_DIRECTORY = "/tmp/runs"
        settings.GEMINI_API_KEY = "fake"
        settings.GITHUB_TOKEN = "fake"
        settings.GITHUB_BRANCH = "main"
        settings.BASE_DIR = "/tmp"
        return settings

    @pytest.mark.asyncio
    async def test_execution_loop(self, mock_objective, mock_settings):
        # Mock dependencies
        mock_gemini = AsyncMock()
        mock_gemini.generate_content.return_value = '{"next_action": "echo test", "thought_process": "testing"}'
        mock_gemini.call_gemini.return_value = '{"next_action": "echo test", "thought_process": "testing"}'
        mock_gemini.tokens_used = 100

        mock_assessor = AsyncMock()
        mock_assessor.assess.return_value = MagicMock(
            cpu_percent=10.0, memory_percent=20.0, disk_percent=30.0,
            processes=[], services={}
        )
        mock_assessor.create_snapshot.return_value = "snapshot.json"

        mock_github = MagicMock()
        mock_github.initialize_run_structure = MagicMock()
        mock_github.start_auto_push_scheduler = AsyncMock()

        # Mock Reporter - ensure update_status is AsyncMock
        mock_reporter = MagicMock()
        mock_reporter.update_status = AsyncMock()

        # Mock Evaluation Result properly (not bool)
        from src.execution.criteria_evaluator import CriteriaEvaluation
        eval_fail = CriteriaEvaluation(success=False, met_criteria=[], metrics={})
        eval_pass = CriteriaEvaluation(success=True, met_criteria=[], metrics={})

        with patch('src.core.objective_runner.GeminiClient', return_value=mock_gemini), \
             patch('src.core.objective_runner.ContextManager'), \
             patch('src.core.objective_runner.StateAssessor', return_value=mock_assessor), \
             patch('src.core.objective_runner.ActionExecutor'), \
             patch('src.core.objective_runner.CriteriaEvaluator'), \
             patch('src.core.objective_runner.MarkdownReporter', return_value=mock_reporter), \
             patch('src.core.objective_runner.GitHubPublisher', return_value=mock_github), \
             patch('src.core.objective_runner.ErrorLogger'), \
             patch('src.core.objective_runner.LearningsStore'), \
             patch('src.core.objective_runner.PatternExtractor'), \
             patch('builtins.open', new_callable=MagicMock):

            runner = ObjectiveRunner(mock_objective, mock_settings, "test_run")

            runner.assess = mock_assessor.assess
            runner.take_snapshot = AsyncMock(return_value={})
            runner.compare_snapshots = AsyncMock(return_value={})

            # Important: runner.reporter is replaced by mock_reporter instance.
            # We don't need to patch update_status separately if we patched the class constructor to return mock_reporter.

            runner.parse_and_execute_action = AsyncMock(return_value={
                "action": "echo test",
                "exit_code": 0,
                "success": True
            })

            # Mock evaluate_success to return object with success attribute
            runner.evaluate_success = AsyncMock(side_effect=[eval_fail, eval_pass])

            result = await runner.run()

            assert result['success'] is True
            assert result['iterations'] > 0
