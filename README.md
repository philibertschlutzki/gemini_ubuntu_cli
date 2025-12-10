# Ubuntu CLI Controller with Web Interface

A production-ready Python system that steers Ubuntu systems via Google Gemini 2.5 Flash API, exposing a secure web interface for remote command execution.

## Architecture

- **FastAPI Web Server**: Handles HTTP requests.
- **Gemini 2.5 Flash API**: Interprets natural language requests into shell commands.
- **Command Executor**: Safely executes commands with whitelisting and sudo support.
- **Rate Limiter**: Manages API quotas.
- **Audit Logging**: Tracks all actions in JSON and text logs.

## Installation

1.  **Prerequisites**: Python 3.10+, Ubuntu.
2.  **Setup**:
    ```bash
    bash scripts/setup.sh
    ```
3.  **Configuration**:
    Edit `.env` and set `GOOGLE_API_KEY` and `API_KEY`.

## Usage

Start the server:
```bash
python -m src.main
```

### API Examples

**Execute Command:**
```bash
curl -X POST http://localhost:8000/api/v1/execute \
  -H "Content-Type: application/json" \
  -d '{"request": "show disk usage", "api_key": "test-secret-key"}'
```

**Check Quota:**
```bash
curl "http://localhost:8000/api/v1/quota?api_key=test-secret-key"
```

## Security

- **Whitelist Only**: Only commands in `config/whitelist.json` (defined in code currently) are allowed.
- **Input Sanitization**: User input is sanitized before sending to LLM.
- **Sudo Access**: Commands run via `sudo -n` to prevent interactive password prompts.

## Testing

Run tests:
```bash
pytest
```
