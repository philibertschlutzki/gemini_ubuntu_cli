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
from typing import Dict, List, Optional, TYPE_CHECKING
from src.shared.models import SystemState, ProcessMetric, ServiceStatus

if TYPE_CHECKING:
    from src.execution.action_executor import ActionExecutor

class StateAssessor:
    """Collects current system state metrics."""

    async def assess(self, action_executor: Optional['ActionExecutor'] = None) -> SystemState:
        """
        Collects comprehensive system state.

        Args:
            action_executor: Optional executor to check active services.

        Returns:
            SystemState object containing metrics.
        """
        # Run potentially blocking I/O in thread pool if needed,
        # but psutil is generally fast enough.

        # 1. CPU Metrics
        cpu_percent = psutil.cpu_percent(interval=1)
        cpu_count = psutil.cpu_count()

        # 2. Memory Metrics
        memory = psutil.virtual_memory()

        # 3. Disk Metrics
        disk = psutil.disk_usage('/')

        # 4. Network Metrics
        net_io = psutil.net_io_counters()

        # 5. Process Monitoring (Top processes)
        processes = []
        for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent']):
            try:
                pinfo = proc.as_dict(attrs=['pid', 'name', 'cpu_percent', 'memory_percent'])
                # Filter low resource processes to reduce noise
                if pinfo['memory_percent'] is not None and pinfo['memory_percent'] > 0.1:
                     processes.append(ProcessMetric(
                        pid=pinfo['pid'],
                        name=pinfo['name'],
                        cpu_percent=pinfo['cpu_percent'] or 0.0,
                        memory_percent=pinfo['memory_percent']
                    ))
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                continue

        # Sort by memory usage
        processes.sort(key=lambda p: p.memory_percent, reverse=True)

        # 6. Service Status
        services = {}
        if action_executor:
            services = await self._check_service_status(action_executor)

        return SystemState(
            timestamp=datetime.utcnow(),
            cpu_percent=cpu_percent,
            cpu_count=cpu_count,
            memory_percent=memory.percent,
            memory_available_mb=memory.available / (1024 * 1024),
            memory_used_mb=memory.used / (1024 * 1024),
            disk_percent=disk.percent,
            disk_available_gb=disk.free / (1024 * 1024 * 1024),
            disk_used_gb=disk.used / (1024 * 1024 * 1024),
            network_bytes_sent=net_io.bytes_sent,
            network_bytes_recv=net_io.bytes_recv,
            processes=processes[:20], # Keep top 20
            services=services,
            custom_metrics={}
        )

    async def _check_service_status(self, action_executor: 'ActionExecutor') -> Dict[str, ServiceStatus]:
        """Check status of common services (nginx, mysql, postgres, etc)"""
        services = {}
        common_services = ['nginx', 'apache2', 'mysql', 'postgresql', 'docker', 'redis-server']

        for service in common_services:
            try:
                # We use action_executor to check service status
                # NOTE: action_executor.execute() takes max_retries default (which is 3).
                # Checking service status is frequent and shouldn't retry or block long.
                # We should override max_retries=0 if possible, but execute() signature uses instance defaults if None.
                # We need to explicitly pass max_retries=1 or use a simpler call.
                # Since execute() is a wrapper for execute_with_retry, we can use it.

                # Check if we can pass max_retries to execute()
                result = await action_executor.execute(f"systemctl is-active {service}", max_retries=1, timeout=5)
                services[service] = ServiceStatus(
                    name=service,
                    running=result.exit_code == 0,
                    status="running" if result.exit_code == 0 else "stopped"
                )
            except Exception:
                services[service] = ServiceStatus(name=service, running=False, status="unknown")

        return services

    async def create_snapshot(self, label: str, run_dir: str, action_executor: Optional['ActionExecutor'] = None):
        """Save system state snapshot"""
        # Get current state
        state = await self.assess(action_executor)

        # Serialize state
        if hasattr(state, 'model_dump'):
            # This returns a dictionary representation of the Pydantic model
            state_data = state.model_dump()
        else:
            state_data = state.__dict__

        # When comparing, we need to access fields from state_data.
        # However, the compare_snapshots method in ObjectiveRunner loads this JSON
        # and expects keys at the top level.
        # BUT wait, the bug was:
        # compare_snapshots loads the snapshot JSON.
        # snapshot JSON structure: {"type": label, "timestamp": ..., "data": state_data}
        # So when ObjectiveRunner does `before["cpu_percent"]`, it fails because `cpu_percent` is inside `data`.
        # I need to fix ObjectiveRunner to access `data` field OR flatten the structure here.
        # Flattening is easier for consumers.

        snapshot = {
            "type": label,
            "timestamp": datetime.now().isoformat(),
            **state_data # Flatten state data into top level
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

    async def create_before_snapshot(self, run_dir: str, action_executor: Optional['ActionExecutor'] = None):
        """Save system state BEFORE changes"""
        return await self.create_snapshot("before", run_dir, action_executor)

    async def create_after_snapshot(self, run_dir: str, action_executor: Optional['ActionExecutor'] = None):
        """Save system state AFTER changes"""
        return await self.create_snapshot("after", run_dir, action_executor)
