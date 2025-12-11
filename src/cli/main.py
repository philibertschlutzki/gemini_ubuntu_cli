"""
Main CLI Entry Point.
"""

import sys
import os
import asyncio
import logging
import argparse
from dotenv import load_dotenv

# Ensure src is in python path
sys.path.append(os.path.join(os.path.dirname(__file__), '../..'))

from src.core.objective_parser import ObjectiveParser
from src.core.objective_runner import ObjectiveRunner
from src.ai.gemini_async import GeminiClient
from src.shared.config import load_config # Stub needed

# Basic logging setup
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('execution.log')
    ]
)
logger = logging.getLogger("main")

async def main():
    parser = argparse.ArgumentParser(description="Gemini Ubuntu CLI v2.0")
    parser.add_argument("objective_file", help="Path to the Markdown objective file")
    args = parser.parse_args()

    # Load env
    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        logger.error("GEMINI_API_KEY not found in .env")
        # For testing purposes, we might want to allow running without API key if we mock it,
        # but strictly speaking it's required.
        # return

    # Parse Objective
    try:
        objective = ObjectiveParser.parse(args.objective_file)
        logger.info(f"Loaded objective: {objective.title}")
    except Exception as e:
        logger.error(f"Failed to parse objective: {e}")
        return

    # Initialize Components
    gemini_client = GeminiClient(api_key=api_key)

    # Run
    runner = ObjectiveRunner(objective, gemini_client)
    await runner.run()

if __name__ == "__main__":
    asyncio.run(main())
