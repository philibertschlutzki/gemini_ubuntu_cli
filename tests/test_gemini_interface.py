"""
Tests for Gemini Interface.
"""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from src.gemini_interface import GeminiInterface
from src.config import settings

@pytest.fixture
def gemini():
    return GeminiInterface()

@pytest.mark.asyncio
async def test_generate_command_mock(gemini):
    # Ensure we are using mock mode or mock the response
    with patch("src.gemini_interface.settings.GOOGLE_API_KEY", "mock-api-key"):
        result = await gemini.generate_command("check disk usage")
        assert result["command_keys"] == ["disk_usage"]
        assert result["command"] == "df -h"
        assert result["confidence"] > 0.9

@pytest.mark.asyncio
async def test_generate_command_chain_mock(gemini):
    with patch("src.gemini_interface.settings.GOOGLE_API_KEY", "mock-api-key"):
        # The mock response in gemini_interface.py looks for "chain" or "and"
        result = await gemini.generate_command("check disk and memory")
        assert "disk_usage" in result["command_keys"]
        assert result["is_chain"] is True
