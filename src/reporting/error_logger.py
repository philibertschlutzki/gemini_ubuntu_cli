from enum import Enum
from datetime import datetime
import json
import os
import logging
from typing import Optional, Dict, Any

logger = logging.getLogger(__name__)

class ErrorLevel(Enum):
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"

class ErrorLogger:
    def __init__(self, log_file: str):
        self.log_file = log_file
        os.makedirs(os.path.dirname(log_file), exist_ok=True)

        if not os.path.exists(log_file):
            with open(log_file, 'w') as f:
                f.write(f"[{self._timestamp()}] INFO - Error log initialized\n")

    def _timestamp(self) -> str:
        """Return formatted timestamp"""
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def log_error(self, iteration: int, level: str, message: str):
        """Generic error logging"""
        entry = f"""[{self._timestamp()}] {level} - Error at Iteration {iteration}
  Message: {message}

"""
        self._write_log(entry)
        logger.error(f"Logged error: {message[:100]}")

    def log_command_error(self,
                         command: str,
                         exit_code: int,
                         stderr: str,
                         stdout: str,
                         duration_ms: int,
                         iteration: int,
                         retry_attempt: int,
                         max_retries: int):
        """Log command execution error"""

        level = ErrorLevel.ERROR if retry_attempt < max_retries else ErrorLevel.CRITICAL

        entry = f"""[{self._timestamp()}] {level.value} - Command Failed at Iteration {iteration}
  Command: {command}
  Exit Code: {exit_code}
  Stderr: {stderr[:200]}
  Retry Attempt: {retry_attempt}/{max_retries}

"""

        self._write_log(entry)
        logger.warning(f"Logged command error: {command[:50]}...")

    def log_max_retries_exceeded(self,
                                 command: str,
                                 iteration: int,
                                 attempts: int,
                                 last_error: str,
                                 gemini_recommendation: Optional[str] = None):
        """Log when max retries exceeded"""

        entry = f"""[{self._timestamp()}] CRITICAL - Max Retries Exceeded at Iteration {iteration}
  Command: {command}
  Total Attempts: {attempts}
  Last Error: {last_error[:200]}
"""

        if gemini_recommendation:
            entry += f"  Recommendation: {gemini_recommendation}\n"

        entry += f"  Action: Logged and continuing\n\n"

        self._write_log(entry)
        logger.error(f"Max retries exceeded for: {command[:50]}...")

    def log_criteria_evaluation_failed(self,
                                      criterion: str,
                                      expected: str,
                                      actual: str,
                                      tolerance: str,
                                      iteration: int):
        """Log when success criterion not met"""

        entry = f"""[{self._timestamp()}] WARNING - Criterion Not Met at Iteration {iteration}
  Criterion: {criterion}
  Expected: {expected}
  Actual: {actual}
  Tolerance: {tolerance}

"""

        self._write_log(entry)
        logger.warning(f"Criterion failed: {criterion}")

    def log_unexpected_output(self,
                              command: str,
                              expected_pattern: str,
                              actual_output: str,
                              iteration: int):
        """Log when command output does not match expectation"""

        entry = f"""[{self._timestamp()}] WARNING - Unexpected Output at Iteration {iteration}
  Command: {command}
  Expected Pattern: {expected_pattern}
  Actual Output (snippet): {actual_output[:200]}

"""
        self._write_log(entry)
        logger.warning(f"Unexpected output for: {command[:50]}...")

    def _write_log(self, entry: str):
        """Write entry to log file"""
        with open(self.log_file, 'a') as f:
            f.write(entry)

    def get_error_summary(self) -> Dict[str, Any]:
        """Get error statistics"""

        error_count = 0
        critical_count = 0
        warning_count = 0

        if not os.path.exists(self.log_file):
             return {
                'warnings': 0,
                'errors': 0,
                'critical': 0,
                'total': 0
            }

        with open(self.log_file, 'r') as f:
            for line in f:
                if 'CRITICAL' in line:
                    critical_count += 1
                elif 'ERROR' in line:
                    error_count += 1
                elif 'WARNING' in line:
                    warning_count += 1

        return {
            'warnings': warning_count,
            'errors': error_count,
            'critical': critical_count,
            'total': warning_count + error_count + critical_count
        }
