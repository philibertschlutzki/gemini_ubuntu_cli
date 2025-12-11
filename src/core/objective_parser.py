import re
import yaml
from pathlib import Path
from typing import Dict, Any, List, Optional
from src.shared.models import ObjectiveSpec, ObjectiveConfig, SuccessCriterion

class ObjectiveParser:
    """Parses Markdown objective files into ObjectiveSpec objects."""

    @staticmethod
    def parse(file_path: Path) -> ObjectiveSpec:
        if not file_path.exists():
            raise FileNotFoundError(f"Objective file not found: {file_path}")

        content = file_path.read_text(encoding="utf-8")

        # 1. Extract Title
        title_match = re.search(r'^#\s+Objective:\s+(.+)$', content, re.MULTILINE)
        title = title_match.group(1).strip() if title_match else "Untitled Objective"

        # 2. Split into sections
        # We look for lines starting with "## "
        sections = {}
        current_section = None
        current_content = []

        lines = content.splitlines()
        for line in lines:
            if line.startswith("## "):
                if current_section:
                    sections[current_section] = "\n".join(current_content).strip()
                current_section = line[3:].strip()
                current_content = []
            elif current_section:
                current_content.append(line)

        # Add last section
        if current_section:
            sections[current_section] = "\n".join(current_content).strip()

        # 3. Process Sections
        primary_goal = sections.get("Primary Goal", "")
        execution_strategy = sections.get("Execution Strategy", None)

        # Success Criteria (List)
        success_criteria = []
        if "Success Criteria" in sections:
            raw_criteria = sections["Success Criteria"]
            # Extract lines starting with - or *
            for line in raw_criteria.splitlines():
                stripped = line.strip()
                if stripped.startswith("- ") or stripped.startswith("* "):
                    # Simple string to SuccessCriterion conversion
                    # In a real implementation, we might parse verification methods more intelligently
                    # For now, we'll map the string to description and use a default verification method
                    desc = stripped[2:].strip()
                    success_criteria.append(SuccessCriterion(
                        description=desc,
                        verification_method="manual_verification" # Default
                    ))

        # 4. Configuration & Metadata (YAML parsing)
        # We merge multiple sections that contain configuration
        config_sections = [
            "Configuration",
            "Pause & Resume",
            "Success Mode",
            "Multiple Solutions",
            "Dependencies", # Check for depends_on here too
            "Tags"
        ]

        merged_config = {}
        dependencies = []
        tags = []

        for section_name in config_sections:
            if section_name in sections:
                section_content = sections[section_name]
                try:
                    # Clean up bullet points for YAML if necessary
                    # If the section is a list of bullets (like Dependencies might be),
                    # YAML might parse it as a list.
                    parsed = yaml.safe_load(section_content)

                    if isinstance(parsed, dict):
                        merged_config.update(parsed)
                    elif isinstance(parsed, list):
                        # Handle list in Dependencies or Tags if strictly a list
                        if section_name == "Dependencies":
                            # If it's a list of strings, maybe dependencies?
                            # Or list of dicts?
                            # The spec says: - depends_on: []
                            # That parses to [{'depends_on': []}]
                            for item in parsed:
                                if isinstance(item, dict) and 'depends_on' in item:
                                    # If depends_on is a list, extend
                                    dep_val = item['depends_on']
                                    if isinstance(dep_val, list):
                                        dependencies.extend(dep_val)
                                elif isinstance(item, str):
                                    # Maybe the string itself is a dependency or description?
                                    # Spec says: - Phase 1 ... (depends_on: [])
                                    # This is tricky to parse with just yaml if it's mixed text.
                                    # Let's fallback to regex for depends_on if YAML fails to give us what we want.
                                    pass
                except yaml.YAMLError:
                    # Fallback or ignore
                    pass

                # Regex fallback for depends_on in text
                if section_name == "Dependencies":
                     # Look for depends_on: [...]
                     dep_matches = re.findall(r'depends_on:\s*\[(.*?)\]', section_content)
                     for match in dep_matches:
                         # split by comma
                         deps = [d.strip().strip("'\"") for d in match.split(',') if d.strip()]
                         dependencies.extend(deps)

        # Handle explicit 'depends_on' in merged_config
        if 'depends_on' in merged_config:
            val = merged_config['depends_on']
            if isinstance(val, list):
                dependencies.extend(val)
            del merged_config['depends_on'] # Remove from config to avoid error in ObjectiveConfig

        # Handle tags
        if 'tags' in merged_config:
            val = merged_config['tags']
            if isinstance(val, list):
                tags = val
            del merged_config['tags']

        # Create ObjectiveConfig
        # Filter merged_config to only allow fields in ObjectiveConfig
        # But we need to be careful about types. Pydantic handles type coercion.

        # Helper to map keys that might differ slightly or handle strict matching
        # ObjectiveConfig has fields: max_iterations, max_tokens, tolerance, command_timeout, ...
        # merged_config might have keys like "pause_on_iteration"

        obj_config = ObjectiveConfig(**merged_config)

        return ObjectiveSpec(
            id=file_path.stem, # filename without extension
            title=title,
            primary_goal=primary_goal,
            success_criteria=success_criteria,
            configuration=obj_config,
            execution_strategy=execution_strategy,
            dependencies=list(set(dependencies)), # deduplicate
            tags=tags,
            original_file_path=str(file_path)
        )
