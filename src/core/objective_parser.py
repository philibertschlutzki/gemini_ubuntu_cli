"""
Objective Parser Module.
Parses Markdown objective files into ObjectiveSpec objects.
"""

import re
import yaml
from typing import Dict, Any, List, Union, Optional
from src.shared.models import (
    ObjectiveSpec,
    SuccessCriterion,
    ObjectiveConfig,
    Phase,
    PercentageTolerance,
    AbsoluteTolerance,
    SuccessModeEnum,
    LogLevelEnum
)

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

        # Dependencies parsing
        dependencies = ObjectiveParser._parse_list_section(content, "Dependencies")
        if not dependencies and 'depends_on' in config_dict:
             dependencies = config_dict['depends_on']
        if isinstance(dependencies, str):
             dependencies = [dependencies]
        # Clean dependencies
        cleaned_deps = []
        if dependencies:
            if isinstance(dependencies, list):
                for d in dependencies:
                    if isinstance(d, str) and d.strip():
                        cleaned_deps.append(d.strip())
        dependencies = cleaned_deps

        phases = ObjectiveParser._parse_phases(content)

        # Parse tags
        tags = []
        tags_section = ObjectiveParser._extract_section(content, "Tags")
        if tags_section:
             match = re.search(r'tags:\s*\[(.*?)\]', tags_section)
             if match:
                 t_str = match.group(1)
                 tags = [t.strip().strip("'").strip('"') for t in t_str.split(',') if t.strip()]
             else:
                 for line in tags_section.split('\n'):
                     if line.strip().startswith('- '):
                         tags.append(line.strip()[2:].strip())

        try:
            config = ObjectiveConfig(**config_dict)
        except Exception as e:
            raise ValueError(f"Invalid configuration: {str(e)}")

        # Validation
        ObjectiveParser.validate_objective(
            config=config,
            success_criteria=success_criteria,
            title=title,
            primary_goal=primary_goal
        )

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
    def validate_objective(config: ObjectiveConfig, success_criteria: List[SuccessCriterion], title: str, primary_goal: str):
        """Validates the parsed objective against critical rules."""
        # CHECK: max_iterations ∈ [1, 100]
        if not (1 <= config.max_iterations <= 100):
            raise ValueError(f"max_iterations must be between 1 and 100, got {config.max_iterations}")

        # CHECK: max_tokens > 0
        if config.max_tokens <= 0:
             raise ValueError(f"max_tokens must be greater than 0, got {config.max_tokens}")

        # CHECK: success_criteria.length >= 1
        if not success_criteria:
            raise ValueError("At least one success criterion is required")

        # CHECK: Alle erforderlichen Felder vorhanden
        if not title:
            raise ValueError("Objective title is missing")
        if not primary_goal:
            raise ValueError("Primary goal is missing")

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
                try:
                    criterion = ObjectiveParser.parse_single_criterion(desc)
                    criteria.append(criterion)
                except ValueError as e:
                    # Log error but maybe continue parsing others?
                    # For now, we allow partial success if at least one is valid,
                    # but validate_objective checks for empty list.
                    # print(f"Warning: Failed to parse criterion '{desc}': {e}")
                    pass
        return criteria

    @staticmethod
    def parse_single_criterion(desc: str) -> SuccessCriterion:
        """
        Parses a single criteria string into a SuccessCriterion object.
        INPUT: "Response time < 500ms (measured via: curl -w '%{time_total}')"
        """
        # Regex to parse the components
        # We look for: Name Operator ValueUnit (measured via: Command)
        # 1. Measurement command (optional)
        measurement_command = None
        match_cmd = re.search(r'\(measured via:\s*(.+?)\)', desc)
        if match_cmd:
            measurement_command = match_cmd.group(1).strip()
            # Remove the command part from desc for further parsing
            desc = desc.replace(match_cmd.group(0), "").strip()

        # Clean trailing parenthesis if any (sometimes regex misses closing)
        desc = desc.replace(')', '').strip()

        # 2. Operator
        # Supported operators: <, >, <=, >=, ==
        # Order matters! <= before <
        operators = ["<=", ">=", "==", "<", ">"]
        operator = None
        split_token = None

        for op in operators:
            # Look for op surrounded by spaces or at appropriate boundaries
            # Regex is safer
            if re.search(re.escape(op), desc):
                # Try to split
                parts = desc.split(op, 1) # Split only on first occurrence
                if len(parts) == 2:
                    operator = op
                    split_token = op
                    break

        if not operator:
             raise ValueError(f"No valid operator found in '{desc}'")

        parts = desc.split(split_token, 1)
        name = parts[0].strip()
        target_part = parts[1].strip()

        # 3. Target Value and Unit
        # "500ms" -> value=500, unit="ms"
        # "150 req/s" -> value=150, unit="req/s"
        # "5" -> value=5, unit=None

        # Regex to separate number from unit
        # Handle "500ms", "500 ms", "500"
        match_val = re.match(r'^([\d\.]+)\s*(.*)$', target_part)
        target_value = 0
        unit = None

        if match_val:
            try:
                val_str = match_val.group(1)
                if '.' in val_str:
                    target_value = float(val_str)
                else:
                    target_value = int(val_str)
                unit = match_val.group(2).strip() or None
            except ValueError:
                 target_value = target_part # Fallback string
        else:
            target_value = target_part

        # Check for inline tolerance
        tolerance = None
        # Not standard, but if user puts tolerance in parens: "(tolerance: 5%)"
        # We might have stripped parens above, need careful handling.
        # Assuming tolerance is handled via Config mostly, or strictly via regex if present.

        return SuccessCriterion(
            name=name,
            target_value=target_value,
            unit=unit,
            operator=operator,
            measurement_command=measurement_command,
            tolerance=tolerance
        )

    @staticmethod
    def parse_tolerance(input_str: str) -> Union[PercentageTolerance, AbsoluteTolerance]:
        """
        Parses tolerance string into Tolerance object.
        INPUT: "5%" -> PercentageTolerance(value=5)
        INPUT: "100ms" -> AbsoluteTolerance(value="100ms")
        """
        input_str = input_str.strip()
        if input_str.endswith('%'):
            try:
                val = float(input_str.rstrip('%'))
                return PercentageTolerance(value=val)
            except ValueError:
                pass

        # Default to absolute
        return AbsoluteTolerance(value=input_str)

    @staticmethod
    def _parse_configuration(content: str) -> Dict[str, Any]:
        section = ObjectiveParser._extract_section(content, "Configuration")
        config = {}
        if section:
            try:
                # Try YAML first
                parsed = yaml.safe_load(section)
                if isinstance(parsed, dict):
                    config = parsed
            except yaml.YAMLError:
                # Fallback to key-value parsing
                for line in section.split('\n'):
                    if ':' in line:
                        key, val = line.split(':', 1)
                        # Clean values
                        key = key.strip()
                        val = val.strip().strip('"').strip("'")

                        # Handle bools
                        if val.lower() == 'true': val = True
                        elif val.lower() == 'false': val = False
                        # Handle ints
                        elif val.isdigit(): val = int(val)

                        config[key] = val

        pause_section = ObjectiveParser._extract_section(content, "Pause & Resume")
        if pause_section:
            try:
                parsed = yaml.safe_load(pause_section)
                if isinstance(parsed, dict):
                    config.update(parsed)
            except:
                pass

        return config

    @staticmethod
    def _parse_list_section(content: str, section_name: str) -> List[str]:
        section = ObjectiveParser._extract_section(content, section_name)
        items = []
        if section:
            try:
                parsed = yaml.safe_load(section)
                if isinstance(parsed, list):
                     if all(isinstance(x, str) for x in parsed):
                         return parsed
            except:
                pass

            for line in section.split('\n'):
                line = line.strip()
                if line.startswith('- '):
                    # Handle dependencies format
                    match_embedded = re.search(r'\(depends_on:\s*\[(.*?)\]\)', line)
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
                        items.append(line[2:].strip())
        return items

    @staticmethod
    def _parse_phases(content: str) -> List[Phase]:
        """
        Parses the Execution Strategy section into Phase objects.
        Example:
        Phase 1: Baseline & Analysis (30 min)
        - Measure current state
        - Identify bottlenecks
        """
        section = ObjectiveParser._extract_section(content, "Execution Strategy")
        if not section:
            return []

        phases = []
        current_phase = None
        current_steps = []

        lines = section.split('\n')
        for line in lines:
            line = line.strip()
            if not line:
                continue

            # Check for Phase header
            match_phase = re.match(r'^(?:Phase\s+\d+|Step\s+\d+)[:.]\s*(.+)$', line, re.IGNORECASE)
            if match_phase:
                # Save previous phase
                if current_phase:
                    phases.append(Phase(
                        name=current_phase,
                        description=current_phase, # Use name as description for now
                        steps=current_steps
                    ))

                current_phase = match_phase.group(1).strip()
                current_steps = []
            elif line.startswith('- '):
                # Step
                current_steps.append(line[2:].strip())

        # Save last phase
        if current_phase:
            phases.append(Phase(
                name=current_phase,
                description=current_phase,
                steps=current_steps
            ))

        return phases
