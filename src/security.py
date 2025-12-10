"""
Security module.
Handles authentication, input sanitization, and command validation.
"""

import re
import shlex
import subprocess
from typing import List
from src.config import settings, ALL_COMMANDS
from src.logger import get_logger

logger = get_logger(__name__)

def validate_api_key(key: str) -> bool:
    """Validates the API key."""
    if not key:
        return False
    # In a real app, use constant time comparison
    return key == settings.API_KEY

def sanitize_user_input(request: str) -> str:
    """
    Sanitizes user input to remove dangerous characters.
    This is for the 'request' string passed to LLM, not the command itself.
    """
    # Remove control characters and non-printable characters
    sanitized = "".join(ch for ch in request if ch.isprintable())
    if sanitized != request:
        logger.warning("User input contained non-printable characters",
                      extra={"original": request, "sanitized": sanitized})
    return sanitized

def validate_command_chain(command_str: str, command_keys: List[str]) -> bool:
    """
    Validates a command chain against the whitelist.

    Args:
        command_str: The full shell command string (e.g. "cmd1 && cmd2")
        command_keys: List of keys from the whitelist corresponding to the commands.
    """
    if not command_keys:
        return False

    # 1. Verify all keys exist in whitelist
    for key in command_keys:
        if key not in ALL_COMMANDS:
            logger.error(f"Command key '{key}' not in whitelist")
            return False

    # 2. Reconstruct the command from keys to verify it matches user intent
    # This is tricky because the LLM might have combined them.
    # A safer approach: The LLM gives us keys AND the command string.
    # We should verify that the command string is composed ONLY of whitelisted commands
    # and allowed operators (&&, ||).

    # Split by operators && and ||
    # We need to be careful about splitting.

    # Normalize spaces
    normalized_cmd = " ".join(command_str.split())

    # We are not effectively validating that 'command_str' is EXACTLY what 'command_keys' implies
    # without a complex parser.
    # HOWEVER, the 'command_executor' executes based on the passed 'command_str' from LLM.
    # The requirement says: "Verify each command_key exists in whitelist".
    # And "Validate no unauthorized commands in chain".

    # Strategy:
    # 1. We trust the LLM provided keys match the intent.
    # 2. We verify that every part of the 'command_str' (split by &&, ||)
    #    matches one of the whitelisted commands associated with the keys.

    parts = re.split(r'\s*(&&|\|\|)\s*', normalized_cmd)

    # Filter out operators
    commands_to_run = [p.strip() for p in parts if p not in ('&&', '||')]

    valid_commands = set()
    for key in command_keys:
        template = ALL_COMMANDS[key]
        # If template has placeholders (e.g. {package}), we can't do exact string match easily here
        # without parsing the parameters.
        # But for now, let's look at the command structure.

        # Simplification for MVP:
        # We assume the LLM constructs the command string correctly.
        # But for security, we should probably RECONSTRUCT the command from keys if possible,
        # OR strictly validate.

        # If we allow the LLM to send the command string, we open a risk.
        # Ideally, we should construct the command string ourselves from the keys.
        # BUT, the prompt says "Command Chaining ... Parse shell && and || operators".

        # Let's check if the base command is allowed.
        pass

    # Better Check:
    # Ensure that for every command in 'commands_to_run', it starts with a known safe binary
    # or matches a pattern.
    # Since our whitelist has full commands like "ps aux", we can check if the command starts with it.
    # Or if it's a template, we check the structure.

    # For this implementation, we will trust the command_keys provided by the LLM
    # but we will cross reference.

    # SECURITY IMPROVEMENT:
    # Instead of blindly accepting the command string, we must ensure it matches the
    # structure of the whitelisted commands associated with the keys.

    # Split the command string by allowed operators && and ||
    # Note: re.split captures the separators if in parens, which is what we want.
    parts = re.split(r'\s*(&&|\|\|)\s*', normalized_cmd)

    # Extract actual command parts (exclude operators)
    executed_cmds = [p.strip() for p in parts if p not in ('&&', '||')]

    if len(executed_cmds) != len(command_keys):
        logger.error(f"Command chain length mismatch. Keys: {len(command_keys)}, Cmds: {len(executed_cmds)}")
        return False

    for i, cmd_part in enumerate(executed_cmds):
        key = command_keys[i]
        template = ALL_COMMANDS[key]

        # If template has no parameters, it should be an exact match
        if "{" not in template:
            if cmd_part != template:
                logger.error(f"Command mismatch. Expected '{template}', got '{cmd_part}'")
                return False
        else:
            # Template has parameters (e.g. "sudo apt install -y {package}")
            # We need to verify that cmd_part matches the template structure.
            # Convert template to regex.
            # Escape regex special chars in template, then replace {param} with safe regex.

            # Escape the template first (but { and } are special so we handle them)
            # Actually, we can split by placeholders.

            # Simple approach: Turn "sudo apt install -y {package}" into "^sudo apt install -y [a-zA-Z0-9_\-\.]+$"

            # Escape all special chars
            regex_pattern = re.escape(template)

            # Replace escaped placeholders (like \{package\}) back to regex capture groups
            # We assume placeholders are like {name}
            # The re.escape will turn { into \{ and } into \}

            # We want to match {some_name}
            # Regex to find \{([a-zA-Z0-9_]+)\}

            # Replace \{...\} with a safe pattern for parameters.
            # Safe pattern: [a-zA-Z0-9_\-\.\/]+ (alphanumeric, dash, underscore, dot, slash)
            # We explicitly disallow shell metacharacters in parameters.

            regex_pattern = re.sub(r'\\{[a-zA-Z0-9_]+\\}', r'[a-zA-Z0-9_\\-\\./]+', regex_pattern)

            # Ensure full match
            regex_pattern = f"^{regex_pattern}$"

            if not re.match(regex_pattern, cmd_part):
                logger.error(f"Command structure mismatch for key '{key}'. Template: '{template}', Got: '{cmd_part}'")
                return False

    return True

def check_sudo_access() -> bool:
    """
    Checks if the current user has passwordless sudo access.
    """
    if not settings.ENABLE_SUDO:
        return False

    try:
        # Try to run a harmless command with sudo -n (non-interactive)
        subprocess.run(
            ["sudo", "-n", "true"],
            check=True,
            capture_output=True
        )
        return True
    except subprocess.CalledProcessError:
        return False
    except FileNotFoundError:
        # sudo not installed
        return False
