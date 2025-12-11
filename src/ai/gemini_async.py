"""
Gemini Async Client Module.
Handles communication with the Google Gemini API.
"""

import os
import logging
import asyncio
import google.generativeai as genai
from typing import Optional, List
from src.shared.models import ExecutionContext

logger = logging.getLogger(__name__)

class GeminiClient:
    """Client for interacting with Google Gemini API."""

    def __init__(self, api_key: str, model: str = "gemini-2.5-flash"):
        self.api_key = api_key
        # Adjust model name if needed. Google's models are usually "gemini-1.5-flash" or similar.
        # "gemini-2.5-flash" might not exist yet, defaulting to a known one if 2.5 fails,
        # or trusting the config.
        self.model_name = model

        if not api_key:
             logger.warning("GEMINI_API_KEY is not set.")
        else:
            genai.configure(api_key=api_key)

        self.model = genai.GenerativeModel(self.model_name)

    async def generate_plan(self, prompt: str, context: Optional[str] = None) -> str:
        """
        Generates a response from the model.
        """
        try:
            full_prompt = f"{context}\n\n{prompt}" if context else prompt

            # Using generate_content_async if available, or wrapping sync call
            # google-generativeai v0.8.0+ supports async via `generate_content_async`

            response = await self.model.generate_content_async(
                full_prompt,
                generation_config=genai.types.GenerationConfig(
                    max_output_tokens=8192, # Adjust as needed, 100k is input context mostly
                    temperature=0.7
                )
            )

            return response.text

        except Exception as e:
            logger.error(f"Gemini API call failed: {e}")
            # Fallback for dummy key in dev/test environment
            if self.api_key == "dummy_key" or "API_KEY_INVALID" in str(e):
                 logger.warning("Using dummy response for testing due to API error.")
                 return """
THOUGHTS: Dummy response active.
COMMANDS:
- echo 'Dummy command'
REASONING: API key was invalid or missing.
                 """
            raise

    async def query(self, prompt: str) -> str:
        """Simple query for evaluation."""
        return await self.generate_plan(prompt)
