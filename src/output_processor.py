"""
Output Processor module.
Analyzes command output, extracts metrics, and generates insights.
"""

import re
from typing import Dict, Any, List
from src.config import settings
from src.logger import get_logger

logger = get_logger(__name__)

class OutputProcessor:
    def process_output(self, command_result: Dict, command_keys: List[str]) -> Dict:
        """
        Processes command output to generate insights.
        """
        raw_output = command_result.get("stdout", "") or command_result.get("stderr", "")

        # Initialize result
        result = {
            "raw_output": raw_output,
            "summary": "Command executed successfully.",
            "metrics_extracted": {},
            "anomalies": [],
            "recommendations": [],
            "severity": "normal"
        }

        if not command_result["success"]:
            result["summary"] = f"Command failed with return code {command_result['return_code']}"
            result["severity"] = "error"
            if command_result.get("stderr"):
                 result["anomalies"].append(f"Error output: {command_result['stderr']}")
            return result

        # Heuristic Analysis based on command type
        # In a full version, we might call Gemini here again to analyze the output.
        # For now, we use regex heuristics.

        for key in command_keys:
            if key == "disk_usage":
                self._analyze_disk_usage(raw_output, result)
            elif key == "memory_info":
                self._analyze_memory_info(raw_output, result)
            elif key == "cpu_load":
                self._analyze_cpu_load(raw_output, result)
            elif key == "systemd_failed":
                self._analyze_failed_units(raw_output, result)

        return result

    def _analyze_disk_usage(self, output: str, result: Dict):
        """Analyzes df -h output."""
        # Find lines with usage > 80%
        # Filesystem      Size  Used Avail Use% Mounted on
        lines = output.splitlines()
        high_usage = []
        for line in lines[1:]: # Skip header
            parts = line.split()
            if len(parts) >= 5:
                try:
                    usage_str = parts[4].replace('%', '')
                    usage = int(usage_str)
                    mount = parts[5] if len(parts) > 5 else parts[0]

                    if usage > 85:
                        high_usage.append(f"{mount} ({usage}%)")
                        result["severity"] = "warning"

                    if mount == "/":
                        result["metrics_extracted"]["root_disk_usage_percent"] = usage

                except ValueError:
                    continue

        if high_usage:
            result["anomalies"].append(f"High disk usage detected on: {', '.join(high_usage)}")
            result["recommendations"].append("Consider cleaning up disk space or checking log files.")
            if result["severity"] == "warning":
                result["summary"] = "Disk usage warning detected."

    def _analyze_memory_info(self, output: str, result: Dict):
        """Analyzes free -h output."""
        # Parse logic for free -h is tricky due to varying units,
        # but let's try to detect if Swap is used heavily.
        if "Swap:" in output:
            # Simple text check
            pass

    def _analyze_cpu_load(self, output: str, result: Dict):
        """Analyzes top output."""
        # load average: 0.00, 0.00, 0.00
        match = re.search(r"load average: ([\d\.]+), ([\d\.]+), ([\d\.]+)", output)
        if match:
            l1, l5, l15 = match.groups()
            result["metrics_extracted"]["load_average_1m"] = float(l1)

            if float(l1) > 4.0: # Arbitrary threshold for single core check
                result["severity"] = "warning"
                result["anomalies"].append(f"High load average detected: {l1}")

    def _analyze_failed_units(self, output: str, result: Dict):
        """Analyzes systemctl list-units --failed."""
        count = 0
        for line in output.splitlines():
            if "loaded units listed" in line: continue
            if "0 loaded units listed" in line: return
            if "UNIT" in line: continue
            if line.strip() == "": continue
            count += 1

        if count > 0:
            result["severity"] = "critical"
            result["anomalies"].append(f"Found {count} failed systemd units")
            result["recommendations"].append("Investigate failed services using 'journalctl -xe'")
