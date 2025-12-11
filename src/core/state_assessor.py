import asyncio
from datetime import datetime
from typing import Dict, Any
from src.execution.action_executor import ActionExecutor
from src.shared.models import SystemState
from src.shared.logger import logger

class StateAssessor:
    """Captures system state snapshots."""

    @staticmethod
    async def get_system_snapshot() -> SystemState:
        logger.debug("Capturing system snapshot...")

        tasks = {
            "uptime": ActionExecutor.execute("uptime"),
            "memory": ActionExecutor.execute("free -m"),
            "disk": ActionExecutor.execute("df -h /"),
            "load": ActionExecutor.execute("cat /proc/loadavg"),
            "processes": ActionExecutor.execute("ps aux --sort=-%cpu | head -n 10")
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

        # Mapping to SystemState fields roughly, putting everything else in process_list_summary or parsing
        # For now, we fit into SystemState structure.
        # Since SystemState expects specific fields, we might need to parse or just store in a flexible way if we change the model.
        # But let's try to map what we can.

        return SystemState(
            timestamp=datetime.utcnow(),
            cpu_usage=0.0, # Placeholder, would need parsing
            memory_usage={"raw": data.get("memory")},
            disk_usage={"raw": data.get("disk")},
            uptime=data.get("uptime", ""),
            process_list_summary=data.get("processes", "")
        )
