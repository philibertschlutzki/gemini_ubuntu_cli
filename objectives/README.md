# Objectives Management

This directory contains the objectives for the Gemini Ubuntu CLI.

## How to create a new objective

1. Copy the `template.md` file.
2. Fill in the required fields.
3. Save the file with a descriptive name (e.g., `nginx_optimization.md`).

## Format

Objectives are defined in Markdown format with specific sections.

### Sections

- **Primary Goal**: The main objective.
- **Success Criteria**: A list of criteria that must be met for the objective to be considered successful. Each criterion can have a measurement command.
- **Configuration**: Settings for the objective execution (e.g., max iterations, timeout).
- **Execution Strategy**: High-level phases for the execution.
- **Dependencies**: List of other objectives that must complete successfully before this one starts.

## Running Objectives

To run a single objective:
```bash
python -m src.cli.main objectives/your_objective.md
```

To run all objectives (respecting dependencies):
```bash
python -m src.cli.main run-all
```
