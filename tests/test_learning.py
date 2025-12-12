import pytest
import asyncio
import json
import os
from unittest.mock import AsyncMock, MagicMock, patch
from src.learning.learnings_store import LearningsStore
from src.learning.pattern_extractor import PatternExtractor
from src.learning.prompt_optimizer import PromptOptimizer

@pytest.fixture
def temp_learnings_dir(tmp_path):
    return str(tmp_path / "learnings")

@pytest.fixture
def learnings_store(temp_learnings_dir):
    return LearningsStore(storage_path=temp_learnings_dir)

@pytest.fixture
def mock_gemini_client():
    client = MagicMock()
    client.call = AsyncMock()
    return client

@pytest.mark.asyncio
async def test_pattern_extractor(mock_gemini_client):
    extractor = PatternExtractor(mock_gemini_client)

    mock_response = json.dumps({
        "pattern_name": "Use apt-get update",
        "description": "Always update before installing",
        "applicable_contexts": ["ubuntu", "installation"]
    })
    mock_gemini_client.call.return_value = mock_response

    result = await extractor.extract_pattern_from_success(
        objective="Install Nginx",
        iteration=1,
        action={"command": "sudo apt-get update && sudo apt-get install nginx"},
        result={"success": True, "output": "Done"},
        evaluation={"improvement_percentage": 100}
    )

    assert result is not None
    assert result["pattern"] == "Use apt-get update"
    assert result["success_rate"] == 1.0
    assert "created_timestamp" in result

def test_learnings_store(learnings_store):
    pattern = {
        "pattern": "Test Pattern",
        "description": "Test Desc",
        "success_rate": 1.0,
        "created_timestamp": "2023-01-01"
    }

    learnings_store.add_successful_pattern(pattern)

    # Reload to test persistence
    store2 = LearningsStore(storage_path=learnings_store.storage_path)
    assert "Test Pattern" in store2.successful_patterns
    assert store2.successful_patterns["Test Pattern"]["success_count"] == 1

    # Add again to test count increment
    store2.add_successful_pattern(pattern)
    assert store2.successful_patterns["Test Pattern"]["success_count"] == 2

    # Test get_relevant_patterns
    patterns = store2.get_relevant_patterns("some context")
    assert len(patterns["successful_patterns"]) == 1
    assert patterns["successful_patterns"][0]["pattern"] == "Test Pattern"

def test_prompt_optimizer(learnings_store):
    optimizer = PromptOptimizer(learnings_store)

    pattern = {
        "pattern": "Optimal Command",
        "description": "Do it this way",
        "success_rate": 0.95
    }
    learnings_store.add_successful_pattern(pattern)

    base_prompt = "Do the task."
    optimized = optimizer.optimize_prompt_with_learnings(base_prompt, "context")

    assert "SUCCESSFUL PATTERNS (apply these):" in optimized
    assert "1. Optimal Command" in optimized
    assert "Success Rate: 95%" in optimized
