"""
Objective Parser Module.
Parses Markdown objective files into ObjectiveSpec objects.
"""

import re
import yaml
from typing import Dict, Any, List
from src.shared.models import ObjectiveSpec, SuccessCriterion, ObjectiveConfig, Phase, Constraint

class ObjectiveParser:
    """Parses Markdown objective files into ObjectiveSpec objects."""

    @staticmethod
    def parse(file_path: str) -> ObjectiveSpec:
        """
        Parses a Markdown file and returns an ObjectiveSpec.

        Args:
            file_path: Path to the markdown file.

        Returns:
            ObjectiveSpec object.
        """
        # Ensure file_path is a string
        file_path_str = str(file_path)
        with open(file_path_str, 'r') as f:
            content = f.read()

        title = ObjectiveParser._extract_title(content)
        primary_goal = ObjectiveParser._extract_section(content, "Primary Goal")
        success_criteria = ObjectiveParser._parse_success_criteria(content)
        config_dict = ObjectiveParser._parse_configuration(content)
        dependencies = ObjectiveParser._parse_list_section(content, "Dependencies")
        # Handle dependencies if they are in config format (key: value) or list format
        # The spec shows dependencies in Configuration section AND Dependencies section.
        # We will check the dedicated section first.

        # In the spec, "Dependencies" section has lines like "- depends_on: []".
        # But also "Configuration" has "depends_on: []".
        # We will parse the "Dependencies" section as a list of strings if simple,
        # or look for "depends_on" in config.

        if not dependencies and 'depends_on' in config_dict:
             dependencies = config_dict['depends_on']

        # Ensure dependencies is a list of strings
        if isinstance(dependencies, str):
             dependencies = [dependencies]

        # Filter out empty strings
        dependencies = [d for d in dependencies if isinstance(d, str) and d.strip()]


        phases = ObjectiveParser._parse_phases(content)

        # Parse tags
        tags = []
        tags_section = ObjectiveParser._extract_section(content, "Tags")
        if tags_section:
             # Look for "tags: [...]" or list
             match = re.search(r'tags:\s*\[(.*?)\]', tags_section)
             if match:
                 t_str = match.group(1)
                 tags = [t.strip().strip("'").strip('"') for t in t_str.split(',') if t.strip()]
             else:
                 # Fallback to lines
                 for line in tags_section.split('\n'):
                     if line.strip().startswith('- '):
                         tags.append(line.strip()[2:].strip())

        # Create config object
        config = ObjectiveConfig(**config_dict)

        return ObjectiveSpec(
            title=title,
            primary_goal=primary_goal,
            success_criteria=success_criteria,
            configuration=config,
            dependencies=dependencies,
            phases=phases,
            tags=tags,
            original_file_path=file_path_str,
            execution_strategy=ObjectiveParser._extract_section(content, "Execution Strategy")
        )

    @staticmethod
    def _extract_title(content: str) -> str:
        match = re.search(r'^# Objective:\s*(.+)$', content, re.MULTILINE)
        if match:
            return match.group(1).strip()
        return "Untitled Objective"

    @staticmethod
    def _extract_section(content: str, section_name: str) -> str:
        pattern = f"## {section_name}\\s*(.*?)(?=\\n## |$)"
        match = re.search(pattern, content, re.DOTALL | re.IGNORECASE)
        if match:
            return match.group(1).strip()
        return ""

    @staticmethod
    def _parse_success_criteria(content: str) -> List[SuccessCriterion]:
        section = ObjectiveParser._extract_section(content, "Success Criteria")
        criteria = []
        for line in section.split('\n'):
            line = line.strip()
            if line.startswith('- '):
                desc = line[2:].strip()
                criteria.append(SuccessCriterion(description=desc))
        return criteria

    @staticmethod
    def _parse_configuration(content: str) -> Dict[str, Any]:
        section = ObjectiveParser._extract_section(content, "Configuration")
        config = {}
        if section:
            try:
                # Try parsing as YAML
                parsed = yaml.safe_load(section)
                if isinstance(parsed, dict):
                    config = parsed
            except yaml.YAMLError:
                # Fallback to simple line parsing if YAML fails (though YAML is expected)
                for line in section.split('\n'):
                    if ':' in line:
                        key, val = line.split(':', 1)
                        config[key.strip()] = val.strip()

        # Also parse "Pause & Resume" section as config if present
        pause_section = ObjectiveParser._extract_section(content, "Pause & Resume")
        if pause_section:
            try:
                parsed = yaml.safe_load(pause_section)
                if isinstance(parsed, dict):
                    config.update(parsed)
            except:
                pass

        # Clean up types where possible (int, bool) if simple parsing was used or YAML didn't catch it
        # Pydantic will handle most type coercion, but good to be clean.
        return config

    @staticmethod
    def _parse_list_section(content: str, section_name: str) -> List[str]:
        section = ObjectiveParser._extract_section(content, section_name)
        items = []
        if section:
            # Check if it's a YAML list
            try:
                # Some lists in markdown might be valid YAML like:
                # - item1
                # - item2
                # But "- depends_on: [val]" is a list of dicts in YAML.
                # We want to handle that specific case or just fallback to line parsing.
                parsed = yaml.safe_load(section)
                if isinstance(parsed, list):
                     # If it is a list of dicts, and they look like dependency definitions
                     # e.g. [{'depends_on': ['setup_nginx']}]
                     # We might want to extract just the values.
                     # But for general list sections, we expect list of strings.
                     # If it parses as simple list of strings, return it.
                     if all(isinstance(x, str) for x in parsed):
                         return parsed
            except:
                pass

            for line in section.split('\n'):
                line = line.strip()
                if line.startswith('- '):
                    # Check for "depends_on: [val]" style
                    # E.g. "- depends_on: ['setup_nginx']"

                    # Case 1: embedded in text (Phase 1 ... (depends_on: ...))
                    match_embedded = re.search(r'\(depends_on:\s*\[(.*?)\]\)', line)

                    # Case 2: Direct YAML-like line "- depends_on: [...]"
                    match_direct = re.search(r'depends_on:\s*\[(.*?)\]', line)

                    if match_embedded:
                        deps = match_embedded.group(1).split(',')
                        for d in deps:
                            d = d.strip().strip("'").strip('"')
                            if d:
                                items.append(d)
                    elif match_direct:
                         deps = match_direct.group(1).split(',')
                         for d in deps:
                            d = d.strip().strip("'").strip('"')
                            if d:
                                items.append(d)
                    else:
                        # Just a normal list item
                        items.append(line[2:].strip())
        return items

    @staticmethod
    def _parse_phases(content: str) -> List[Phase]:
        # This is a bit more complex as Phases might be nested or custom format
        # For now, we will try to extract them from "Execution Strategy" if it looks structured
        # Or just return empty list as it's optional
        return []

