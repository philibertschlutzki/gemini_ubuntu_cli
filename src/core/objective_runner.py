"""
Objective Runner Module.
Orchestrates the main execution loop.
"""

import asyncio
import logging
import re
from typing import List, Dict, Any
from src.shared.models import ObjectiveSpec, ExecutionResult
from src.core.state_assessor import StateAssessor
from src.execution.action_executor import ActionExecutor
from src.ai.gemini_async import GeminiClient # type: ignore
from src.core.context_manager import ContextManager
# from src.reporting.markdown_reporter import MarkdownReporter # Week 3
# from src.execution.criteria_evaluator import CriteriaEvaluator # Week 2

logger = logging.getLogger(__name__)

class ObjectiveRunner:
    """Executes an objective through the main loop."""

    def __init__(self, objective: ObjectiveSpec, gemini_client: Any):
        self.objective = objective
        self.gemini_client = gemini_client
        self.state_assessor = StateAssessor()
        self.action_executor = ActionExecutor(timeout_seconds=objective.configuration.command_timeout)
        self.context_manager = ContextManager()
        self.history: List[ExecutionResult] = []
        self.learnings: Dict[str, Any] = {'successful': [], 'failed': []}

    async def run(self):
        """Main execution loop."""
        logger.info(f"Starting objective: {self.objective.title}")

        for iteration in range(1, self.objective.configuration.max_iterations + 1):
            logger.info(f"Iteration {iteration}/{self.objective.configuration.max_iterations}")

            # a) ASSESS
            state = await self.state_assessor.assess()

            # b) BUILD PROMPT
            prompt = self.context_manager.build_prompt(
                self.objective, state, iteration, self.learnings, self.history
            )

            # c) CALL GEMINI
            logger.info("Asking Gemini for plan...")
            response = await self.gemini_client.generate_plan(prompt)
            logger.debug(f"Gemini response: {response}")

            # d) PARSE COMMANDS
            commands = self._parse_commands(response)

            if not commands:
                if "SUCCESS" in response:
                    logger.info("Gemini indicates success.")
                    break
                logger.warning("No commands found in response.")

            # e) EXECUTE
            results = await self.action_executor.execute_all(commands)
            self.history.extend(results)

            # f) EVALUATE (Week 2 stub)
            # For now, we rely on Gemini saying "SUCCESS" or just running commands.

            # g) LOG (Week 3 stub)
            # await self.reporter.update_status(...)

            await asyncio.sleep(1) # Brief pause

        logger.info("Objective execution finished.")

    def _parse_commands(self, response: str) -> List[str]:
        """Extracts commands from the Gemini response."""
        commands = []

        # Look for "COMMANDS:" section
        if "COMMANDS:" in response:
            parts = response.split("COMMANDS:")
            if len(parts) > 1:
                cmd_section = parts[1].split("REASONING:")[0]
                for line in cmd_section.split('\n'):
                    line = line.strip()
                    if line.startswith('- ') or line.startswith('* '):
                        cmd = line[2:].strip()
                        # Clean up backticks if present
                        cmd = cmd.strip('`')
                        if cmd:
                            commands.append(cmd)

        # Fallback: Look for ```bash blocks
        if not commands:
            code_blocks = re.findall(r'```(?:bash|sh)?\n(.*?)```', response, re.DOTALL)
            for block in code_blocks:
                for line in block.split('\n'):
                    line = line.strip()
                    if line and not line.startswith('#'):
                        commands.append(line)

        return commands
