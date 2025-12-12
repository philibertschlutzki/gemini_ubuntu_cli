"""
Gemini Async Client Module.
Handles communication with the Google Gemini API with robust error handling and tracking.
"""

import os
import logging
import asyncio
import json
import re
from typing import Optional, List, Dict, Any
import google.generativeai as genai
from google.api_core import exceptions as google_exceptions

from src.ai.cost_tracker import CostTracker

logger = logging.getLogger(__name__)

class GeminiAPIError(Exception):
    pass

class ContextTooLargeError(GeminiAPIError):
    pass

class GeminiClient:
    """Client for interacting with Google Gemini API."""

    def __init__(self, api_key: str, model: str = "gemini-2.5-flash", max_tokens: int = 100000):
        self.api_key = api_key
        self.model_name = model
        self.max_tokens = max_tokens
        self.tokens_used = 0  # Initialize tokens_used

        self.cost_tracker = CostTracker()

        if not api_key:
             logger.warning("GEMINI_API_KEY is not set.")
        else:
            genai.configure(api_key=api_key)

        self.model = genai.GenerativeModel(self.model_name)

    async def call_gemini(self, prompt: str) -> str:
        """
        Calls Gemini API with error handling, retries, and cost tracking.
        Matches the requested structure in the prompt.
        """
        try:
            # Estimate tokens for request
            input_tokens = self.estimate_tokens(prompt)

            response = await self._call_with_retry(
                prompt,
                genai.types.GenerationConfig(
                    max_output_tokens=2000,
                    temperature=0.7,
                )
            )

            response_text = response.text
            output_tokens = self.estimate_tokens(response_text)

            # Use real usage metadata if available, otherwise estimated
            if hasattr(response, 'usage_metadata'):
                input_tokens = response.usage_metadata.prompt_token_count
                output_tokens = response.usage_metadata.candidates_token_count

            self.tokens_used += input_tokens + output_tokens

            self.cost_tracker.add_usage(
                input_tokens=input_tokens,
                output_tokens=output_tokens
            )

            return response_text

        except google_exceptions.InvalidArgument:
            # Prompt too long?
            raise ContextTooLargeError("Prompt too large for context window")
        except google_exceptions.ResourceExhausted:
            # Should have been handled by _call_with_retry, but if it bubbles up:
            raise GeminiAPIError("Resource exhausted after retries")
        except Exception as e:
            raise GeminiAPIError(f"Gemini API error: {str(e)}")

    async def _call_with_retry(self, prompt, config, retries=3):
        for attempt in range(1, retries + 1):
            try:
                response = await self.model.generate_content_async(
                    contents=prompt,
                    generation_config=config
                )
                return response
            except google_exceptions.ResourceExhausted:
                if attempt < retries:
                    wait_time = 2 ** attempt  # Exponential backoff
                    logger.warning(f"Rate limit hit. Retrying in {wait_time}s...")
                    await asyncio.sleep(wait_time)
                else:
                    raise
            except Exception:
                # Re-raise other exceptions immediately or handle specific ones
                raise

    def estimate_tokens(self, text: str) -> int:
        """
        Rough estimation of tokens.
        """
        return len(text) // 4

    # --- Backward Compatibility / Existing Methods ---

    async def generate_plan(self, prompt: str) -> str:
        """Generate action plan using Gemini API (Legacy wrapper around call_gemini)"""
        return await self.call_gemini(prompt)

    async def generate_text(self, prompt: str) -> str:
        """Simple text generation."""
        return await self.call_gemini(prompt)

    async def query(self, prompt: str) -> str:
        """Alias for compatibility."""
        return await self.call_gemini(prompt)

    def parse_action_plan(self, response_text: str) -> Dict[str, Any]:
        """Parse action plan from Gemini response"""

        # Try JSON parsing first
        json_match = re.search(r'\{[\s\S]*\}', response_text)
        if json_match:
            try:
                json_data = json.loads(json_match.group())
                if 'commands' in json_data and 'actions' not in json_data:
                     json_data['actions'] = json_data.pop('commands')

                if 'actions' in json_data:
                    return json_data
            except json.JSONDecodeError:
                pass

        # Fallback: Plain text command parsing
        actions = []
        lines = response_text.split('\n')
        for line in lines:
            if line.strip().startswith('$') or line.strip().startswith('> '):
                cmd = line.strip()[2:].strip()
                if cmd:
                    actions.append({"command": cmd, "requires_sudo": False})

        if actions:
            return {"actions": actions, "reasoning": "Parsed from plain text"}

        return {"actions": []}
