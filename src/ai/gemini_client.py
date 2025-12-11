import google.generativeai as genai
from typing import Optional, List, Any
from src.shared.config import settings
from src.shared.logger import logger

class GeminiClient:
    """Interface for Google Gemini API."""

    def __init__(self):
        if not settings.GEMINI_API_KEY or settings.GEMINI_API_KEY == "dummy":
            logger.warning("GEMINI_API_KEY is missing or dummy. AI features will fail.")

        genai.configure(api_key=settings.GEMINI_API_KEY)
        self.model = genai.GenerativeModel(settings.GEMINI_MODEL)

    async def generate_content(self, prompt: str, image_path: Optional[str] = None) -> str:
        """Generates content from the model."""
        logger.debug(f"Sending request to Gemini ({settings.GEMINI_MODEL})...")

        try:
            # We can support images if needed, but CLI mostly text
            contents = [prompt]

            # Simple retry logic for API calls could be here or in caller
            # For now, direct call
            response = await self.model.generate_content_async(
                contents,
                generation_config=genai.types.GenerationConfig(
                    max_output_tokens=settings.GEMINI_MAX_TOKENS_PER_REQUEST,
                    temperature=0.1 # Low temp for deterministic actions
                )
            )

            if response.text:
                return response.text
            else:
                return ""

        except Exception as e:
            logger.error(f"Gemini API Error: {e}")
            raise
