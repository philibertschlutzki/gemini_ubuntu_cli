import json
from src.ai.gemini_client import GeminiClient
from src.ai.prompt_builder import PromptBuilder
from src.shared.models import ObjectiveSpec, SystemSnapshot
from src.shared.logger import logger

class CriteriaEvaluator:
    """Evaluates if objective success criteria are met using Gemini."""

    def __init__(self, gemini_client: GeminiClient):
        self.gemini = gemini_client

    async def evaluate(self, objective: ObjectiveSpec, snapshot: SystemSnapshot) -> bool:
        logger.debug("Evaluating success criteria...")
        prompt = PromptBuilder.build_evaluation_prompt(objective, snapshot)

        try:
            response = await self.gemini.generate_content(prompt)

            # Clean up markdown code blocks if present
            clean_response = response.strip()
            if clean_response.startswith("```json"):
                clean_response = clean_response[7:]
            if clean_response.startswith("```"):
                clean_response = clean_response[3:]
            if clean_response.endswith("```"):
                clean_response = clean_response[:-3]

            data = json.loads(clean_response)
            met = data.get("met", False)
            details = data.get("details", "No details provided.")

            logger.info(f"Evaluation Result: {met} - {details}")
            return met

        except json.JSONDecodeError:
            logger.error("Failed to parse evaluation response as JSON.")
            return False
        except Exception as e:
            logger.error(f"Evaluation error: {e}")
            return False
