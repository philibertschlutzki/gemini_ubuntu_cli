import asyncio
import json
import re
from datetime import datetime
from typing import Optional, List, Dict
from src.shared.logger import logger

class PatternExtractor:
    def __init__(self, gemini_client):
        self.gemini_client = gemini_client

    async def extract_pattern_from_success(self,
                                          objective: str,
                                          iteration: int,
                                          action: dict,
                                          result: dict,
                                          evaluation: dict) -> Optional[dict]:
        """Extrahiere Pattern aus erfolgreicher Aktion"""

        # Baue Extraction-Prompt für Gemini
        prompt = f"""Analyze this successful action and extract a reusable pattern:

OBJECTIVE: {objective}
ITERATION: {iteration}

ACTION TAKEN:
Command: {action.get('command')}

RESULT:
Success: {result.get('success')}
Output: {str(result.get('output', 'N/A'))[:500]}

EVALUATION:
Improvement: {evaluation.get('improvement_percentage', 0)}%

TASK: Extract a general pattern that can be applied to similar objectives.
Format response as JSON with pattern_name, description, applicable_contexts.
"""

        try:
            response = await self.gemini_client.call(prompt)
            pattern_data = self._extract_json(response)

            if not pattern_data:
                return None

            pattern = {
                "pattern": pattern_data.get("pattern_name"),
                "description": pattern_data.get("description"),
                "applicable_contexts": pattern_data.get("applicable_contexts", []),
                "success_rate": 1.0,
                "created_timestamp": datetime.now().isoformat(),
            }

            logger.info(f"✅ Extracted pattern: {pattern['pattern']}")
            return pattern

        except Exception as e:
            logger.error(f"Pattern extraction failed: {str(e)}")
            return None

    def _extract_json(self, text: str) -> Optional[dict]:
        """Extrahiere JSON aus Text"""

        json_match = re.search(r'\{.*\}', text, re.DOTALL)

        if not json_match:
            return None

        try:
            return json.loads(json_match.group())
        except json.JSONDecodeError:
            return None
