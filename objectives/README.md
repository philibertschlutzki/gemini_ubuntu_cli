# Objectives Management

This directory contains the Markdown files defining the objectives for the Gemini Ubuntu CLI system.

## Usage

1. **Create a new Objective:**
   Copy `template.md` to a new file (e.g., `nginx_tuning.md`) and edit it.

2. **Run a specific Objective:**
   ```bash
   python -m src.cli.main objectives/nginx_tuning.md
   ```

3. **Run All Objectives:**
   ```bash
   python -m src.cli.main run-all
   ```

## File Structure

- `template.md`: A template with all available configuration options.
- `*.md`: Your objective definitions.

## Dependencies

Dependencies are defined in the YAML configuration or implicitly via order. The scheduler respects `depends_on`.

Example:
```yaml
depends_on: ["database_setup"]
```
