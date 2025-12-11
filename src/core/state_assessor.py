import asyncio
from datetime import datetime
from typing import Dict, Any
from src.execution.action_executor import ActionExecutor
from src.shared.models import SystemSnapshot
from src.shared.logger import logger

class StateAssessor:
    """Captures system state snapshots."""

    @staticmethod
    async def get_system_snapshot() -> SystemSnapshot:
        logger.debug("Capturing system snapshot...")

        tasks = {
            "uptime": ActionExecutor.execute("uptime"),
            "memory": ActionExecutor.execute("free -m"),
            "disk": ActionExecutor.execute("df -h /"),
            "load": ActionExecutor.execute("cat /proc/loadavg")
        }

        results = await asyncio.gather(*tasks.values())
        data = {}

        for key, result in zip(tasks.keys(), results):
            if result.exit_code == 0:
                data[key] = result.stdout.strip()
            else:
                data[key] = f"Error: {result.stderr}"

        # Simple parsing could be added here, but raw output is often fine for LLM context
        # The LLM can parse "free -m" output itself.

        return SystemSnapshot(
            timestamp=datetime.utcnow(),
            data=data
        )
