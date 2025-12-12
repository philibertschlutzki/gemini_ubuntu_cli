# Fortgeschrittene Konfiguration

> Diese Datei richtet sich an Benutzer, die über die Grundkonfiguration hinausgehen möchten.

## Inhaltsverzeichnis

1. [Gemini API Konfiguration](#gemini-api-konfiguration)
2. [System-Permissions](#system-permissions)
3. [GitHub Integration optimieren](#github-integration-optimieren)
4. [Performance-Tuning](#performance-tuning)
5. [Custom Executors](#custom-executors)
6. [Umgebungsvariablen Referenz](#umgebungsvariablen-referenz)

---

## Gemini API Konfiguration

### Modell-Auswahl

Verschiedene Gemini-Modelle haben unterschiedliche Leistungen und Kosten:

| Modell | Geschwindigkeit | Qualität | Kosten | Empfohlen für |
| --- | --- | --- | --- | --- |
| `gemini-2.5-flash` | 🚀 Sehr schnell | 🌟 Gut | 💵 Günstig | Schnelle Aufgaben, Tests |
| `gemini-1.5-flash-latest` | 🌟 Schnell | 🌟 Gut | 💵 Günstig | Normale Aufgaben |
| `gemini-1.5-pro-latest` | 🙈 Langsam | 🜠 Excellent | 💶💶 Teuer | Komplexe Aufgaben |

**Empfehlungen:**
- Tests: `gemini-2.5-flash`
- Produktion: `gemini-1.5-flash-latest` (Ausgewogenheit)
- Komplexe Ziele: `gemini-1.5-pro-latest`

```ini
# Best Practice für Kosten-Optimierung
GEMINI_MODEL=gemini-2.5-flash
GEMINI_MAX_TOKENS_PER_REQUEST=50000
GEMINI_COST_LIMIT_USD=10.0
```

### Token-Verwaltung

Tokens = Abrechnung. Ein Token ≈ 4 Zeichen.

```ini
# Sparsam (schnelle Aufgaben)
GEMINI_MAX_TOKENS_PER_REQUEST=30000  # Kosten: ~$0.0009 pro Request

# Ausgewogen (normale Aufgaben)
GEMINI_MAX_TOKENS_PER_REQUEST=100000  # Kosten: ~$0.003 pro Request

# Großer Kontext (komplexe Aufgaben)
GEMINI_MAX_TOKENS_PER_REQUEST=200000  # Kosten: ~$0.006 pro Request
```

### Rate Limiting

Gemini API hat Rate Limits:

```ini
# Befehle pro Minute
GEMINI_REQUESTS_PER_MINUTE=60

# Falls Sie häufig das Limit erreichen:
# - Reduzieren Sie max_iterations in Objectives
# - Erhöhen Sie command_timeout (weniger requests)
# - Nutzen Sie Batch-Anfragen
```

---

## System-Permissions

### Benutzer-Einrichtung (Sicher)

**Erstellen Sie einen dedizierten Benutzer für den Agenten:**

```bash
# Als root
sudo adduser agent-runner
sudo usermod -aG sudo agent-runner

# Ohne Passwort-Abfrage für bestimmte Befehle (sudo)
sudo visudo

# Hinzufügen:
agent-runner ALL=(ALL) NOPASSWD: /usr/bin/apt, /usr/bin/systemctl, /bin/bash

# Speichern: Ctrl+X, Y, Enter
```

### Root-Zugriff minimieren

```ini
# Konservativ (empfohlen)
SUDO_ENABLED=true
ROOT_ENABLED=false

# Aggressiv (nicht empfohlen)
SUDO_ENABLED=true
ROOT_ENABLED=true

# Sparsam (sehr limited)
SUDO_ENABLED=false
ROOT_ENABLED=false
```

---

## GitHub Integration optimieren

### Automatische Commits

```ini
# Alle 5 Minuten (häufig)
AUTO_COMMIT_INTERVAL_MINUTES=5

# Alle 20 Minuten (normal)
AUTO_COMMIT_INTERVAL_MINUTES=20

# Alle 60 Minuten (selten)
AUTO_COMMIT_INTERVAL_MINUTES=60
```

### Branch-Strategie

```ini
# Hauptbranch für Logs
GITHUB_BRANCH=main

# Separate Branches für Prod/Dev
GITHUB_BRANCH=logs/production  # Produktion
GITHUB_BRANCH=logs/staging     # Testing
```

### Webhook-Integration

Erhalten Sie Benachrichtigungen bei Fehlern:

1. GitHub Repo → Settings → Webhooks
2. "Add webhook"
3. Payload URL: `https://your-server.com/webhook`
4. Events: "Push events"
5. "Add webhook"

---

## Performance-Tuning

### Speicher-Optimierung

```ini
# Kleiner Footprint
MEMORY_LIMIT_GB=20
GEMINI_MAX_TOKENS_PER_REQUEST=30000

# Großer Kontext (bessere Entscheidungen)
MEMORY_LIMIT_GB=80
GEMINI_MAX_TOKENS_PER_REQUEST=150000
```

### Command-Timeout

In `objectives/*.md`:

```yaml
command_timeout: 300      # Für schnelle Befehle (5 Minuten)
command_timeout: 1200     # Für Downloads (20 Minuten)
command_timeout: 3600     # Für kompilierungen (60 Minuten)
```

### Iterationen optimieren

```yaml
max_iterations: 2         # Einfache Aufgaben
max_iterations: 5         # Normale Aufgaben
max_iterations: 10        # Komplexe Aufgaben
max_iterations: 20        # Sehr komplexe Aufgaben
```

---

## Custom Executors

### Skripte statt Befehle

Übergebenc komplexe Aufgaben
 an Bash-Skripte:

```bash
#!/bin/bash
# scripts/custom_check.sh

if command -v htop &> /dev/null; then
    echo "htop is installed"
    exit 0
else
    echo "htop is NOT installed"
    exit 1
fi
```

In deinem Objective:

```markdown
## Success Criteria
- Custom Skript /scripts/custom_check.sh kann ausgeführt werden mit Exit-Code 0
```

### Python Custom Checks

```python
# scripts/health_check.py
#!/usr/bin/env python3
import subprocess
import sys

def check_disk_space():
    result = subprocess.run(['df', '-h', '/'], capture_output=True, text=True)
    usage = result.stdout.split('\n')[1].split()[4]
    percent = int(usage.rstrip('%'))
    return percent < 90

if __name__ == "__main__":
    if check_disk_space():
        print("Disk space: OK")
        sys.exit(0)
    else:
        print("Disk space: CRITICAL")
        sys.exit(1)
```

Ausführen:

```bash
python3 scripts/health_check.py
```

---

## Umgebungsvariablen Referenz

### Vollständige `.env` Template

```ini
# ==================================
# GitHub Configuration
# ==================================
GITHUB_TOKEN=ghp_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
GITHUB_REPO=username/repo-name
GITHUB_BRANCH=main
AUTO_COMMIT_INTERVAL_MINUTES=10

# ==================================
# Gemini API Configuration
# ==================================
GEMINI_API_KEY=AIzaSyxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
GEMINI_MODEL=gemini-2.5-flash
GEMINI_COST_LIMIT_USD=5.0
GEMINI_MAX_TOKENS_PER_REQUEST=100000
GEMINI_REQUESTS_PER_MINUTE=60

# ==================================
# System Configuration
# ==================================
SYSTEM_USER=ubuntu
MEMORY_LIMIT_GB=40
LOG_DIRECTORY=./logs
SNAPSHOT_DIRECTORY=./snapshots
RUNS_DIRECTORY=./runs

# ==================================
# Execution Settings
# ==================================
SUDO_ENABLED=true
ROOT_ENABLED=false
COMMAND_TIMEOUT_DEFAULT=600

# ==================================
# Logging & Monitoring
# ==================================
LOG_LEVEL=INFO
DEBUG_MODE=false
TELEMETRY_ENABLED=true
```

### Variablen in der Priorität

1. `.env` Datei (höchste Priorität)
2. Umgebungsvariablen (export VAR=value)
3. Defaults im Code (niedrigste Priorität)

---

## Best Practices

1. **Backup vor großen Änderungen**
   ```bash
   cp .env .env.backup
   ```

2. **Testen mit einfachen Objectives zuerst**
   ```bash
   python -m src.cli.main objectives/simple.md
   ```

3. **Überwachen Sie die Kosten**
   ```bash
   # GitHub: Schau dir cost.log in deinem Log-Repo an
   ```

4. **Versioniere deine Objectives**
   ```bash
   git add objectives/
   git commit -m "objectives: add new goals"
   ```

---

**Letzte Aktualisierung:** Dezember 2025
