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

logger = logging.getLogger(__name__)

class GeminiAPIError(Exception):
    pass

class GeminiClient:
    """Client for interacting with Google Gemini API."""

    def __init__(self, api_key: str, model: str = "gemini-2.5-flash", max_tokens: int = 100000):
        self.api_key = api_key
        self.model_name = model
        self.max_tokens = max_tokens

        # Mock Token Manager for now, as it's not in the prompt's file list
        self.token_manager = None
        self.cost_tracker = None

        if not api_key:
             logger.warning("GEMINI_API_KEY is not set.")
        else:
            genai.configure(api_key=api_key)

        self.model = genai.GenerativeModel(self.model_name)

    async def generate_plan(self, prompt: str) -> str:
        """Generate action plan using Gemini API"""

        try:
            # Build generation config
            config = genai.types.GenerationConfig(
                max_output_tokens=8192,
                temperature=0.7,
                top_p=0.95
            )

            # Call Gemini API
            # Note: We use generate_content_async.
            # In case of 429, we retry.
            response = await self._call_with_retry(prompt, config)

            # Extract text
            response_text = response.text

            # Track tokens/cost if metadata available
            # usage_metadata is available in newer SDKs
            if hasattr(response, 'usage_metadata'):
                self._track_usage(response.usage_metadata)

            logger.info(f"Gemini generated plan ({len(response_text)} chars)")

            return response_text

        except google_exceptions.ResourceExhausted as e:
            # 429 Rate limit
            logger.warning(f"Rate limit hit: {e}")
            raise GeminiAPIError("Rate limit hit")
        except google_exceptions.GoogleAPIError as e:
            raise GeminiAPIError(f"Gemini API error: {str(e)}")
        except asyncio.TimeoutError:
            raise GeminiAPIError("Gemini API timeout")
        except Exception as e:
            raise GeminiAPIError(f"Unexpected Gemini error: {str(e)}")

    async def _call_with_retry(self, prompt, config, retries=3):
        for attempt in range(retries):
            try:
                response = await self.model.generate_content_async(
                    contents=prompt,
                    generation_config=config
                )
                return response
            except google_exceptions.ResourceExhausted:
                if attempt < retries - 1:
                    wait = 5 * (attempt + 1)
                    logger.warning(f"Rate limit, retrying in {wait}s...")
                    await asyncio.sleep(wait)
                else:
                    raise
            except Exception as e:
                # Other errors might not be retriable, but network glitches could be.
                # For now re-raise others.
                if "500" in str(e) or "503" in str(e):
                    if attempt < retries - 1:
                        await asyncio.sleep(2)
                        continue
                raise

    def _track_usage(self, metadata):
        """Track token usage."""
        # Stub for token tracking
        input_tokens = metadata.prompt_token_count
        output_tokens = metadata.candidates_token_count
        logger.debug(f"Tokens: In={input_tokens}, Out={output_tokens}")

    async def generate_text(self, prompt: str) -> str:
        """Simple text generation (alias for generate_plan for now)."""
        return await self.generate_plan(prompt)

    async def query(self, prompt: str) -> str:
        """Alias for compatibility."""
        return await self.generate_plan(prompt)

    def parse_action_plan(self, response_text: str) -> Dict[str, Any]:
        """Parse action plan from Gemini response"""

        # Try JSON parsing first
        json_match = re.search(r'\{[\s\S]*\}', response_text)
        if json_match:
            try:
                json_data = json.loads(json_match.group())
                # Normalize commands/actions key
                if 'commands' in json_data and 'actions' not in json_data:
                     # Convert command objects if needed, or just rename key
                     # The prompt template expects 'actions', but if Gemini returns 'commands'
                     # we should handle it.
                     # Prompt Module 3 pseudocode used 'commands'.
                     # ObjectiveRunner used 'actions'.
                     # ContextManager prompt asks for "actions".
                     json_data['actions'] = json_data.pop('commands')

                # Check if actions is list of strings or objects?
                # ContextManager asks for list of objects {command, description}
                # Module 3 pseudocode parsed command objects.

                # Ensure we return dict with 'actions' list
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
