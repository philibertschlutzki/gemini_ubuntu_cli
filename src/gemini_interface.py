"""
Gemini Interface module.
Handles interaction with Google Gemini API, prompt engineering, and retry logic.
"""

import json
import time
import asyncio
import google.generativeai as genai
from google.api_core import exceptions
from typing import Dict, Optional, List
from src.config import settings, READ_ONLY_COMMANDS, WRITE_COMMANDS, COMMAND_CATEGORIES
from src.logger import get_logger

logger = get_logger(__name__)

# Configure GenAI
if settings.GOOGLE_API_KEY != "dummy":
    genai.configure(api_key=settings.GOOGLE_API_KEY)

class GeminiInterface:
    def __init__(self):
        self.model = genai.GenerativeModel(settings.GEMINI_MODEL)
        self.system_prompt = self._build_system_prompt()

    def _build_system_prompt(self) -> str:
        """Constructs the system prompt with context."""
        # Detect system info if possible, or use placeholders
        ubuntu_version = "Unknown (Host)"
        try:
            with open("/etc/issue.net", "r") as f:
                ubuntu_version = f.read().strip()
        except FileNotFoundError:
            pass

        return f"""
You are an expert Linux system administrator and command orchestrator.

Your task: Analyze user requests and suggest optimal Linux commands to execute.

AVAILABLE COMMANDS (READ-ONLY):
{json.dumps(READ_ONLY_COMMANDS, indent=2)}

AVAILABLE COMMANDS (WRITE - with sudo):
{json.dumps(WRITE_COMMANDS, indent=2)}

COMMAND CATEGORIES:
{json.dumps(COMMAND_CATEGORIES, indent=2)}

RULES:
1. ONLY suggest commands from the provided lists
2. ALWAYS respond with valid JSON format ONLY - no other text
3. If a request requires multiple related commands, chain them with && or ||
4. Validate all suggested commands exist in whitelist before suggesting
5. Assess risk level: low (read-only), medium (single write), high (multiple writes/reboot)
6. Provide confidence score 0.0-1.0
7. For monitoring tasks, suggest optimal check interval
8. Never suggest commands outside the whitelist
9. For unclear requests, suggest clarification instead of guessing

RESPONSE FORMAT (STRICT JSON ONLY):
{{
  "command_keys": ["key1", "key2"],
  "command": "actual_shell_command_with_operators",
  "is_chain": true/false,
  "chain_length": 1,
  "reasoning": "Why this command solves the problem",
  "confidence": 0.85,
  "suggested_interval": "5m or null",
  "risk_level": "low|medium|high",
  "related_commands": ["key1", "key2"]
}}

SYSTEM CONTEXT:
Ubuntu Version: {ubuntu_version}
Available Tools: docker=unknown, systemd=true
"""

    async def generate_command(self, user_request: str) -> Dict:
        """
        Generates a command based on user request using Gemini API.
        Includes retry logic with exponential backoff.
        """
        if settings.GOOGLE_API_KEY == "dummy" or settings.GOOGLE_API_KEY == "mock-api-key":
             # Return mock response for testing/dev without key
             logger.info("Using MOCK Gemini response")
             return self._mock_response(user_request)

        prompt = f"""
USER REQUEST:
{user_request}

Respond ONLY with valid JSON. No explanations. No markdown.
"""

        attempt = 0
        delay = settings.RETRY_INITIAL_DELAY

        while attempt < settings.RETRY_MAX_ATTEMPTS:
            try:
                start_time = time.time()

                # Call API
                response = await asyncio.to_thread(
                    self.model.generate_content,
                    [self.system_prompt, prompt],
                    generation_config=genai.types.GenerationConfig(
                        temperature=settings.GEMINI_TEMPERATURE,
                        max_output_tokens=settings.GEMINI_MAX_OUTPUT_TOKENS
                    )
                )

                # Parse output
                text_response = response.text.strip()

                # Remove markdown code blocks if present
                if text_response.startswith("```json"):
                    text_response = text_response[7:]
                if text_response.startswith("```"):
                    text_response = text_response[3:]
                if text_response.endswith("```"):
                    text_response = text_response[:-3]

                result = json.loads(text_response.strip())

                logger.info(f"Gemini API request successful", extra={
                    "duration": time.time() - start_time,
                    "tokens": response.usage_metadata.total_token_count if response.usage_metadata else 0
                })

                return result

            except (exceptions.ResourceExhausted, exceptions.ServiceUnavailable, exceptions.GatewayTimeout, TimeoutError) as e:
                logger.warning(f"Gemini API error (attempt {attempt+1}/{settings.RETRY_MAX_ATTEMPTS}): {str(e)}")
                if isinstance(e, exceptions.ResourceExhausted):
                    # Quota exceeded - maybe don't retry immediately or wait longer?
                    # But per prompt: "Retry on ... resource exhausted"
                    pass

                attempt += 1
                if attempt < settings.RETRY_MAX_ATTEMPTS:
                    logger.info(f"Retrying in {delay} seconds...")
                    await asyncio.sleep(delay)
                    delay = min(delay * settings.RETRY_BACKOFF_MULTIPLIER, settings.RETRY_MAX_DELAY)
                else:
                    logger.error("Max retries exceeded for Gemini API")
                    raise e

            except exceptions.InvalidArgument as e:
                logger.error(f"Invalid argument to Gemini API: {e}")
                raise e # Don't retry

            except json.JSONDecodeError as e:
                logger.error(f"Failed to parse Gemini JSON response: {e}")
                # Retry once for bad JSON? The prompt says "Retry once".
                if attempt == 0:
                     attempt += 1
                     continue
                raise e

            except Exception as e:
                logger.error(f"Unexpected error in Gemini interface: {e}")
                raise e

    def _mock_response(self, user_request: str) -> Dict:
        """Returns a mock response for testing."""
        lower_req = user_request.lower()

        if "chain" in lower_req or "and" in lower_req:
             return {
                "command_keys": ["disk_usage", "memory_info"],
                "command": "df -h && free -h",
                "is_chain": True,
                "chain_length": 2,
                "reasoning": "User asked for multiple things",
                "confidence": 0.9,
                "suggested_interval": "5m",
                "risk_level": "low"
            }
        elif "disk" in lower_req:
            return {
                "command_keys": ["disk_usage"],
                "command": "df -h",
                "is_chain": False,
                "chain_length": 1,
                "reasoning": "User asked for disk usage",
                "confidence": 0.99,
                "suggested_interval": "1h",
                "risk_level": "low"
            }
        elif "update" in lower_req:
            return {
                "command_keys": ["package_update"],
                "command": "sudo apt update",
                "is_chain": False,
                "chain_length": 1,
                "reasoning": "User asked to update packages",
                "confidence": 0.95,
                "suggested_interval": "1d",
                "risk_level": "medium"
            }
        else:
            return {
                "command_keys": ["system_info"],
                "command": "hostnamectl && uname -a",
                "is_chain": True,
                "chain_length": 2,
                "reasoning": "Default system info",
                "confidence": 0.8,
                "suggested_interval": None,
                "risk_level": "low"
            }

gemini_client = GeminiInterface()
