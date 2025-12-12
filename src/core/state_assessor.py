"""
State Assessor Module.
Collects system metrics and state information.
"""

import asyncio
import psutil
import platform
import socket
import json
import os
from datetime import datetime
from src.shared.models import SystemState

class StateAssessor:
    """Collects current system state metrics."""

    async def assess(self) -> SystemState:
        """
        Collects comprehensive system state.

        Returns:
            SystemState object containing metrics.
        """
        # Run potentially blocking I/O in thread pool if needed,
        # but psutil is generally fast enough.
        # For disk I/O or network scans, async wrapping is good.

        loop = asyncio.get_event_loop()

        # Use psutil for metrics
        cpu_usage = psutil.cpu_percent(interval=0.1)
        memory = psutil.virtual_memory()
        disk = psutil.disk_usage('/')

        # Get uptime
        boot_time = datetime.fromtimestamp(psutil.boot_time())
        uptime_delta = datetime.now() - boot_time
        uptime_str = str(uptime_delta)

        # Process summary (top 5 by CPU)
        processes = []
        for proc in psutil.process_iter(['pid', 'name', 'cpu_percent']):
            try:
                processes.append(proc.info)
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                pass

        processes.sort(key=lambda p: p['cpu_percent'], reverse=True)
        top_processes = processes[:5]
        process_summary = ", ".join([f"{p['name']} ({p['cpu_percent']}%)" for p in top_processes])

        # Network info
        net_io = psutil.net_io_counters()
        network_stats = {
            "bytes_sent": net_io.bytes_sent,
            "bytes_recv": net_io.bytes_recv
        }

        # Services (mock for now or basic check)
        # Real service check requires systemctl which we can run via subprocess
        # For basic state, we skip heavy shell calls here to keep it fast,
        # unless requested.
        services = {}

        return SystemState(
            cpu_usage=cpu_usage,
            memory_usage={
                "total": memory.total,
                "available": memory.available,
                "percent": memory.percent
            },
            disk_usage={
                "total": disk.total,
                "used": disk.used,
                "free": disk.free,
                "percent": disk.percent
            },
            process_list_summary=process_summary,
            uptime=uptime_str,
            network=network_stats,
            services=services
        )

    async def create_snapshot(self, label: str, run_dir: str):
        """Save system state snapshot"""
        # Get current state
        state = await self.assess()

        # Serialize state
        # Convert SystemState to dict manually or using model_dump if it's a Pydantic model
        if hasattr(state, 'model_dump'):
            state_data = state.model_dump()
        else:
            state_data = state.__dict__

        snapshot = {
            "type": label,
            "timestamp": datetime.now().isoformat(),
            "data": state_data
        }

        # Ensure directory exists
        snapshots_dir = os.path.join(run_dir, "snapshots")
        os.makedirs(snapshots_dir, exist_ok=True)

        # Save as JSON
        filename = f"{label}.json"
        filepath = os.path.join(snapshots_dir, filename)

        with open(filepath, 'w') as f:
            json.dump(snapshot, f, indent=2, default=str)

        return filepath

    async def create_before_snapshot(self, run_dir: str):
        """Save system state BEFORE changes"""
        return await self.create_snapshot("before", run_dir)

    async def create_after_snapshot(self, run_dir: str):
        """Save system state AFTER changes"""
        return await self.create_snapshot("after", run_dir)
