# Ubuntu CLI-Steuerung mit Gemini KI und Web-Interface

Eine produktionsreife Python-Anwendung zur Steuerung von Ubuntu-Systemen mithilfe der Google Gemini 2.5 Flash API mit sicherer Web-Schnittstelle für die Fernbefehlsausführung.

## 🎯 Was ist Gemini Ubuntu CLI?

Dieses Projekt verbindet die Macht der KI mit der Systemverwaltung. Mit natürlichsprachigen Anfragen können Sie Linux-Befehle auf dem Ubuntu-System ausführen, ohne selbst die exakte Befehlssyntax kennen zu müssen. Die KI übersetzt Ihre Anfrage in sichere, geprüfte Shell-Befehle.

### Zentrale Merkmale

- **KI-gesteuerte Befehlsgenerierung**: Natürlichsprachige Anfragen werden automatisch in Linux-Befehle umgewandelt
- **Web-API mit FastAPI**: RESTful API für einfache Integration und Fernzugriff
- **Intelligente Sicherheit**: Befehlswhitelisting und Eingabevalidierung schützen vor unbefugten Zugriffen
- **Rate-Limiting**: Schutz vor Missbrauch durch Kontingentmanagement
- **Umfassende Protokollierung**: Detaillierte Audit-Logs in JSON und Textformat für Nachvollziehbarkeit
- **Befehlverkettung**: Unterstützung für komplexe Befehle mit `&&` und `||` Operatoren
- **Lernfähigkeit**: Das System kann aus Benutzerfeedback lernen und sich optimieren

---

## 📋 Systemanforderungen

Bevor Sie beginnen, stellen Sie sicher, dass Ihr System folgende Anforderungen erfüllt:

| Anforderung | Version | Beschreibung |
|------------|---------|-------------|
| **Ubuntu/Debian** | 20.04 LTS oder neuer | Basisbetriebssystem |
| **Python** | 3.10+ | Programmiersprache für die Anwendung |
| **pip** | Neueste Version | Python-Paketmanager |
| **Google API-Schlüssel** | Erforderlich | Für Zugriff auf Gemini API |
| **sudo-Zugriff** | Erforderlich | Für privilegierte Befehle |
| **Internet** | Stabil | Für Google Gemini API-Kommunikation |

### Optionale Voraussetzungen

- **Docker**: Falls Sie die Anwendung containerisieren möchten
- **Git**: Zur Verwaltung des Repositories

---

## 🚀 Installation und Konfiguration

### Schritt 1: Repository klonen

Klonen Sie das Repository auf Ihren lokalen Computer oder Server:

```bash
git clone https://github.com/philibertschlutzki/gemini_ubuntu_cli.git
cd gemini_ubuntu_cli
```

### Schritt 2: Python-Umgebung einrichten

Erstellen Sie eine isolierte Python-Umgebung und aktivieren Sie sie:

```bash
# Virtuelle Umgebung erstellen
python3 -m venv venv

# Virtuelle Umgebung aktivieren (Linux/macOS)
source venv/bin/activate

# Oder auf Windows:
# venv\Scripts\activate
```

### Schritt 3: Abhängigkeiten installieren

Installieren Sie alle erforderlichen Python-Pakete:

```bash
# Automatische Installation aller Abhängigkeiten
pip install -r requirements.txt
```

**Wichtige Abhängigkeiten:**

- **fastapi** & **uvicorn**: Web-Framework und Server
- **google-generativeai**: Anbindung zur Gemini KI-API
- **pydantic**: Datenvalidierung und Konfiguration
- **python-dotenv**: Umgebungsvariablen-Management
- **pytest**: Framework für automatisierte Tests

### Schritt 4: Google API-Schlüssel besorgen

Um die Gemini API nutzen zu können, benötigen Sie einen kostenlosen API-Schlüssel von Google:

1. Besuchen Sie [Google AI Studio](https://aistudio.google.com/app/apikey)
2. Melden Sie sich mit Ihrem Google-Konto an
3. Klicken Sie auf **"Create API Key"**
4. Wählen Sie **"Create API key in new project"** oder nutzen Sie ein bestehendes Projekt
5. Kopieren Sie den generierten API-Schlüssel

### Schritt 5: Umgebungsvariablen konfigurieren

Erstellen Sie eine `.env`-Datei im Hauptverzeichnis des Projekts:

```bash
# Erstellen Sie die .env-Datei
cp .env.example .env  # Falls vorhanden, oder manuell erstellen
```

Öffnen Sie die `.env`-Datei und fügen Sie folgende Einstellungen hinzu:

```bash
# ============================================
# GOOGLE GEMINI API KONFIGURATION
# ============================================
GOOGLE_API_KEY=your-google-api-key-here
GEMINI_MODEL=gemini-2.5-flash

# ============================================
# WEB-SERVER KONFIGURATION
# ============================================
API_HOST=0.0.0.0  # Oder 127.0.0.1 für lokalen Zugriff nur
API_PORT=8000
API_KEY=their-secret-key-you-set  # Wählen Sie einen starken Schlüssel!
ENV=production

# ============================================
# RATE-LIMITING (API-Schutz)
# ============================================
RATE_LIMIT_REQUESTS_PER_DAY=500
RATE_LIMIT_REQUESTS_PER_MINUTE=60
RATE_LIMIT_REQUESTS_PER_HOUR=200

# ============================================
# BEFEHLSAUSFÜHRUNG
# ============================================
ENABLE_SUDO=true           # Erlaube sudo-Befehle
ENABLE_WRITE_OPERATIONS=true  # Erlaube Schreiboperationen
COMMAND_TIMEOUT=60         # Maximale Befehlsdauer in Sekunden

# ============================================
# SICHERHEIT
# ============================================
CORS_ORIGINS=["http://localhost:3000", "http://localhost:8080"]

# ============================================
# PROTOKOLLIERUNG
# ============================================
LOG_LEVEL=INFO  # DEBUG, INFO, WARNING, ERROR, CRITICAL
```

**⚠️ Sicherheitshinweis**: Schützen Sie Ihre `.env`-Datei! Sie wird automatisch zu `.gitignore` hinzugefügt und sollte niemals ins Repository hochgeladen werden.

---

## 📖 Verwendung und Bedienung

### Starten des Servers

Starten Sie die Anwendung mit folgendem Befehl:

```bash
# Mit Python direkt
python -m src.main

# Oder mit Uvicorn
uvicorn src.main:app --host 0.0.0.0 --port 8000 --reload
```

Sie sollten eine Ausgabe ähnlich dieser sehen:

```
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     Application startup complete
```

**Tipp**: Der Server läuft standardmäßig auf `http://localhost:8000`. Die `/docs` Route zeigt die interaktive Swagger-Dokumentation.

### API-Grundlagen

Die API kommuniziert über HTTP-Anfragen. Hier sind die wichtigsten Konzepte:

| Konzept | Erklärung |
|---------|-----------|
| **Endpoint** | Die URL zum Aufrufen einer Funktion (z.B. `/api/v1/execute`) |
| **Request** | Die Anfrage mit Daten, die Sie an den Server senden |
| **Response** | Die Antwort des Servers mit Ergebnissen |
| **API-Schlüssel** | Authentifizierungstoken für Sicherheit |

---

## 🔧 Haupt-API-Endpoints für Anfänger

### 1. **Befehl ausführen** (Wichtigster Endpoint)

Der Kern der Anwendung: Schreiben Sie auf natürlich, was Sie tun möchten, und die KI führt den passenden Befehl aus.

**Endpoint**: `POST /api/v1/execute`

**Was Sie senden (Request)**:

```json
{
  "request": "Zeige mir die Festplattennutzung",
  "api_key": "your-secret-api-key"
}
```

**Was Sie bekommen (Response)**:

```json
{
  "id": "request-uuid",
  "status": "success",
  "command_suggested": "df -h",
  "command_executed": "df -h",
  "output": "Filesystem      Size  Used Avail Use% Mounted on\n...",
  "insights": "Disk usage is at 45%",
  "execution_time_ms": 125,
  "timestamp": "2024-12-10T20:22:00Z"
}
```

**Praktische Beispiele mit curl**:

```bash
# Beispiel 1: Festplattennutzung prüfen
curl -X POST http://localhost:8000/api/v1/execute \
  -H "Content-Type: application/json" \
  -d '{
    "request": "Wie viel Speicherplatz ist verfügbar?",
    "api_key": "your-secret-api-key"
  }'

# Beispiel 2: Systemauslastung überprüfen
curl -X POST http://localhost:8000/api/v1/execute \
  -H "Content-Type: application/json" \
  -d '{
    "request": "Zeige mir die CPU-Auslastung",
    "api_key": "your-secret-api-key"
  }'

# Beispiel 3: RAM-Speicher prüfen
curl -X POST http://localhost:8000/api/v1/execute \
  -H "Content-Type: application/json" \
  -d '{
    "request": "Wie viel RAM-Speicher nutze ich?",
    "api_key": "your-secret-api-key"
  }'

# Beispiel 4: Prozesse auflisten
curl -X POST http://localhost:8000/api/v1/execute \
  -H "Content-Type: application/json" \
  -d '{
    "request": "Zeige mir alle laufenden Prozesse",
    "api_key": "your-secret-api-key"
  }'
```

---

### 2. **Verfügbares Rate-Limit prüfen**

Überwachen Sie Ihr tägliches API-Kontingent.

**Endpoint**: `GET /api/v1/quota?api_key=your-secret-api-key`

**Response**:

```json
{
  "allowed": true,
  "requests_remaining_today": 450,
  "requests_remaining_hour": 55,
  "requests_remaining_minute": 59,
  "reset_at_utc": "2024-12-11T00:00:00Z"
}
```

**Beispiel mit curl**:

```bash
curl "http://localhost:8000/api/v1/quota?api_key=your-secret-api-key"
```

---

### 3. **Befehlsverlauf abrufen**

Siehe alle Befehle, die Sie ausgeführt haben.

**Endpoint**: `GET /api/v1/history?api_key=your-secret-api-key&limit=50&offset=0`

**Parameter**:
- `api_key`: Ihr API-Schlüssel
- `limit`: Anzahl der Einträge (Standard: 50)
- `offset`: Anzahl zu überspringende Einträge (für Pagination)

**Beispiel**:

```bash
curl "http://localhost:8000/api/v1/history?api_key=your-secret-api-key&limit=10"
```

---

### 4. **Whitelist verfügbarer Befehle abrufen**

Sehen Sie, welche Befehle Sie ausführen dürfen.

**Endpoint**: `GET /api/v1/commands/whitelist?api_key=your-secret-api-key`

Diese zeigt zwei Kategorien:

**Lese-Befehle** (Sicher, keine Änderungen):
```json
{
  "process_list": "ps aux",
  "disk_usage": "df -h",
  "memory_info": "free -h",
  "cpu_load": "top -bn1 | head -20",
  "system_uptime": "uptime",
  ...
}
```

**Schreib-Befehle** (Mit sudo, können Änderungen vornehmen):
```json
{
  "package_update": "sudo apt update",
  "package_upgrade": "sudo apt upgrade -y",
  "package_install": "sudo apt install -y {package}",
  "service_restart": "sudo systemctl restart {service}",
  ...
}
```

---

### 5. **Feedback abgeben** (Für Verbesserung)

Helfen Sie dem System zu lernen, indem Sie Feedback geben.

**Endpoint**: `POST /api/v1/feedback/{command_id}`

**Was Sie senden**:

```json
{
  "rating": 5,
  "comment": "Der Befehl hat perfekt funktioniert"
}
```

**Beispiel**:

```bash
curl -X POST "http://localhost:8000/api/v1/feedback/abc-123-uuid" \
  -H "Content-Type: application/json" \
  -d '{
    "rating": 5,
    "comment": "Gut gelöst"
  }'
```

---

### 6. **Gesundheitsstatus prüfen**

Überprüfen Sie, ob die Anwendung läuft.

**Endpoint**: `GET /api/v1/health`

**Response**:

```json
{
  "status": "healthy",
  "gemini_api": "connected",
  "timestamp": "2024-12-10T20:25:00Z"
}
```

---

## 📚 Verfügbare Befehle

Das System hat zwei Arten von vordefinierten Befehlen:

### Lese-Befehle (Lesezugriff, sicher)

| Befehl | Beschreibung | Beispiel-Anfrage |
|--------|-------------|------------------|
| `process_list` | Alle laufenden Prozesse | "Zeige laufende Prozesse" |
| `process_tree` | Prozessbaum | "Zeige Prozessbaum" |
| `disk_usage` | Festplattenbelegung | "Wie viel Speicherplatz?" |
| `disk_usage_detailed` | Detaillierte Festplattennutzung | "Welche Ordner verbrauchen Platz?" |
| `memory_info` | RAM-Auslastung | "Wie viel RAM ist verfügbar?" |
| `system_uptime` | System-Betriebsdauer | "Wie lange läuft das System?" |
| `cpu_load` | CPU-Auslastung | "Wie ist die CPU-Last?" |
| `cpu_info` | CPU-Informationen | "Zeige CPU-Details" |
| `system_info` | Basis-Systeminformationen | "Systeminfo" |
| `ubuntu_version` | Ubuntu-Versionsnummer | "Welche Ubuntu-Version?" |
| `system_logs_recent` | Aktuelle Systemlogs | "Aktuelle Logs zeigen" |
| `system_logs_errors` | Fehler-Logs | "Zeige Fehler" |
| `network_connections` | Netzwerkverbindungen | "Zeige offene Verbindungen" |
| `network_ss` | Sockets und Verbindungen | "Netzwerk-Status" |
| `open_ports` | Offene Ports | "Welche Ports sind offen?" |
| `firewall_status` | Firewall-Status | "Firewall-Status anzeigen" |
| `docker_ps` | Laufende Docker-Container | "Docker-Container zeigen" |
| `docker_images` | Verfügbare Docker-Images | "Docker-Images auflisten" |
| `package_list` | Installierte Pakete zählen | "Wie viele Pakete?" |
| `systemd_failed` | Fehlerhafte Systemd-Dienste | "Fehlerhafte Dienste zeigen" |

**Beispiel-Anfrage**:
```bash
curl -X POST http://localhost:8000/api/v1/execute \
  -H "Content-Type: application/json" \
  -d '{
    "request": "Zeige mir alle installierten Pakete",
    "api_key": "your-secret-api-key"
  }'
```

### Schreib-Befehle (Mit Änderungen, benötigen sudo)

| Befehl | Beschreibung | Beispiel-Anfrage |
|--------|-------------|------------------|
| `package_update` | Paketverzeichnis aktualisieren | "Aktualisiere Paketlisten" |
| `package_upgrade` | Pakete upgraden | "Führe Update durch" |
| `package_install` | Paket installieren | "Installiere nano" |
| `service_restart` | Dienst neustarten | "Starte Apache2 neu" |
| `service_start` | Dienst starten | "Starte SSH-Dienst" |
| `service_stop` | Dienst stoppen | "Stoppe Nginx" |
| `service_status` | Dienst-Status | "Status von MySQL prüfen" |
| `service_enable` | Dienst beim Boot aktivieren | "MySQL beim Start aktivieren" |
| `service_disable` | Dienst beim Boot deaktivieren | "Deaktiviere SSH-Autostart" |
| `system_reboot` | System neustarten | "Bitte Neustarten" |
| `system_shutdown` | System herunterfahren | "System ausschalten" |
| `clear_cache` | Speicher-Cache leeren | "RAM-Cache leeren" |

**Beispiel-Anfrage mit Parameter**:
```bash
curl -X POST http://localhost:8000/api/v1/execute \
  -H "Content-Type: application/json" \
  -d '{
    "request": "Installiere das Paket curl",
    "api_key": "your-secret-api-key"
  }'
```

---

## 🔐 Sicherheit und Best Practices

### Sicherheitsmechanismen

Das System nutzt mehrere Sicherheitsebenen:

#### 1. **Befehlswhitelisting**

Nur vorgenehmigte Befehle können ausgeführt werden. Die KI darf NICHT beliebige Befehle generieren.

```python
# Nur diese Befehle sind erlaubt:
ALLOWED_COMMANDS = {
    "disk_usage": "df -h",
    "memory_info": "free -h",
    ...
}
```

#### 2. **Eingabevalidierung**

Benutzereingaben werden bereinigt und validiert, bevor sie zur KI gesendet werden.

```bash
# Gefährlich: Wird bereinigt
"Zeige mir $(rm -rf /)\n\x00"

# Bereinigt:
"Zeige mir"
```

#### 3. **API-Schlüssel-Authentifizierung**

Jede Anfrage erfordert einen gültigen API-Schlüssel:

```bash
# Ungültiger Schlüssel = 403 Forbidden
curl -X POST http://localhost:8000/api/v1/execute \
  -d '{"request": "...", "api_key": "wrong-key"}'

# Richtig:
curl -X POST http://localhost:8000/api/v1/execute \
  -d '{"request": "...", "api_key": "correct-key"}'
```

#### 4. **Rate-Limiting**

Schutz vor Missbrauch durch Anfrage-Kontingente:

- **Pro Tag**: 500 Anfragen
- **Pro Stunde**: 200 Anfragen
- **Pro Minute**: 60 Anfragen

```bash
# Wird abgelehnt, wenn Limit überschritten:
HTTP/1.1 429 Too Many Requests
{"detail": "Rate limit exceeded"}
```

#### 5. **Sudo-Schutz**

Priviliegierte Befehle nutzen `sudo -n` (non-interactive), was Passwortabfragen verhindert:

```bash
# Sichere Ausführung mit sudo
sudo -n bash -c "apt update"
```

#### 6. **Audit-Logging**

Alle Befehle werden protokolliert für Nachvollziehbarkeit:

```json
{
  "timestamp": "2024-12-10T20:30:45Z",
  "request_id": "abc-123",
  "command": "df -h",
  "status": "success",
  "user_api_key_hash": "sha256:...",
  "return_code": 0
}
```

### Best Practices für Anfänger

1. **Starker API-Schlüssel**: Nutzen Sie lange, zufällige Schlüssel
   ```bash
   # ✅ Gut
   API_KEY="$(openssl rand -hex 32)"
   
   # ❌ Schlecht
   API_KEY="password123"
   ```

2. **Über HTTPS**: Im produktiven Betrieb immer HTTPS verwenden
   ```bash
   # ❌ Unverschlüsselt
   http://server.com:8000/api/v1/execute
   
   # ✅ Verschlüsselt
   https://server.com:8000/api/v1/execute
   ```

3. **Firewall-Einstellungen**: Beschränken Sie Zugriff auf vertraute Systeme
   ```bash
   # Nur lokale Verbindungen
   API_HOST=127.0.0.1
   API_PORT=8000
   
   # Oder mit UFW
   sudo ufw allow from 192.168.1.100 to any port 8000
   ```

4. **Schreiboperationen sperren**: Im Test-Betrieb
   ```bash
   # .env
   ENABLE_WRITE_OPERATIONS=false
   ENABLE_SUDO=false
   ```

5. **Logs überwachen**: Regelmäßig Audit-Logs prüfen
   ```bash
   # Logs anschauen
   tail -f logs/audit_trail.json
   tail -f logs/system.log
   ```

6. **Befehlsverkettung verstehen**: `&&` vs `||`
   ```bash
   # && = Befehl 2 nur wenn Befehl 1 erfolgreich
   "Aktualisiere Pakete und installiere curl"
   # Wird zu: apt update && apt install -y curl
   
   # || = Befehl 2 nur wenn Befehl 1 fehlschlägt
   "Versuche Datei zu löschen, sonst zeige Fehler"
   # Wird zu: rm datei.txt || echo "Fehler"
   ```

---

## 🧪 Testen und Debugging

### Unit-Tests ausführen

Das Projekt enthält automatisierte Tests. Führen Sie sie aus mit:

```bash
# Alle Tests
pytest

# Mit Details
pytest -v

# Nur ein Test-File
pytest tests/test_command_executor.py

# Mit Coverage-Report
pytest --cov=src --cov-report=html
```

### Manuelles Testen mit Swagger

Besuchen Sie die interaktive API-Dokumentation:

```
http://localhost:8000/docs
```

Hier können Sie:
- Alle Endpoints sehen
- Parameter eingeben
- Direkt testen
- Responses sehen

### Logging aktivieren

Für detaillierte Debugging-Informationen:

```bash
# .env
LOG_LEVEL=DEBUG
```

Dann sehen Sie in den Logs:
```
DEBUG: Starting Gemini API request...
DEBUG: API Response: {"command": "df -h", ...}
DEBUG: Executing command with sudo...
DEBUG: Command completed in 125ms
```

### Häufige Probleme

| Problem | Ursache | Lösung |
|---------|--------|--------|
| `GOOGLE_API_KEY not set` | Fehlender API-Schlüssel | `.env` prüfen und Schlüssel hinzufügen |
| `Rate limit exceeded` | Zu viele Anfragen | Warten bis Kontingent resettet, oder Limits in `.env` erhöhen |
| `Command not in whitelist` | Befehl nicht erlaubt | Nur erlaubte Befehle verwenden |
| `Connection refused` | Server läuft nicht | `python -m src.main` starten |
| `Permission denied (sudo)` | Sudo-Konfiguration | `sudo -n` testen: `sudo -n true` |

---

## 🏗️ Projektstruktur für Anfänger

```
gemini_ubuntu_cli/
│
├── src/                          # Kern-Programmcode
│   ├── main.py                  # Einstiegspunkt, startet Server
│   ├── config.py                # Einstellungen & Befehlslisten
│   ├── command_executor.py      # Führt Befehle aus
│   ├── gemini_interface.py      # Kommuniziert mit KI
│   ├── security.py              # Sicherheitsprüfungen
│   ├── rate_limiter.py          # Kontingent-Management
│   ├── command_optimizer.py     # Lernt aus Feedback
│   ├── output_processor.py      # Verarbeitet Ergebnisse
│   └── logger.py                # Protokollierung
│
├── api/                         # Web-API Code
│   ├── routes.py               # API-Endpoints
│   └── schemas.py              # Daten-Strukturen
│
├── tests/                       # Automatisierte Tests
│   └── test_*.py               # Test-Dateien
│
├── logs/                        # Protokoll-Dateien (wird erstellt)
│   ├── system.log              # Allgemeine Logs
│   └── audit_trail.json        # Sicherheits-Logs
│
├── data/                        # Datenspeicher (wird erstellt)
│   ├── command_history.json    # Befehlverlauf
│   ├── feedback_log.json       # Benutzer-Feedback
│   └── cache.json              # Zwischenspeicher
│
├── .env                         # Ihre geheimen Einstellungen ⚠️
├── .gitignore                   # Dateien zum Ignorieren
├── requirements.txt             # Python-Abhängigkeiten
└── README.md                    # Diese Datei
```

---

## 🚀 Erweiterte Szenarien

### Szenario 1: Docker-Containerisierung

Für einfachere Bereitstellung:

```dockerfile
# Dockerfile
FROM python:3.10
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["python", "-m", "src.main"]
```

```bash
# Bauen und ausführen
docker build -t gemini-cli .
docker run -e GOOGLE_API_KEY=your-key -p 8000:8000 gemini-cli
```

### Szenario 2: Benutzerdefinierte Befehle hinzufügen

Um neue Befehle zur Whitelist hinzuzufügen:

1. Öffnen Sie `src/config.py`
2. Fügen Sie zur `READ_ONLY_COMMANDS` oder `WRITE_COMMANDS` ein:

```python
READ_ONLY_COMMANDS = {
    ...
    "my_custom_command": "my_command_here",
    ...
}
```

3. Starten Sie den Server neu

### Szenario 3: Eigene Nginx/Apache Verwaltung

```bash
# Beispiel-Anfragen
curl -X POST http://localhost:8000/api/v1/execute \
  -d '{
    "request": "Starte Apache2 neu",
    "api_key": "your-key"
  }'

# Die KI generiert: sudo systemctl restart apache2
```

---

## 📞 Hilfe und Support

### Logs prüfen

Bei Problemen zuerst die Logs ansehen:

```bash
# Aktuelle Logs live überwachen
tail -f logs/system.log

# Nur Fehler
grep "ERROR\|CRITICAL" logs/system.log

# Audit-Trail prüfen
tail -f logs/audit_trail.json
```

### Häufig gestellte Fragen

**F: Kann ich beliebige Befehle ausführen?**
A: Nein, nur Befehle auf der Whitelist. Das schützt vor Missbrauch.

**F: Wie viel kostet die Nutzung?**
A: Google bietet kostenlose Kontingente. Prüfen Sie die [Pricing-Seite](https://ai.google.dev/pricing).

**F: Was passiert mit meinen Daten?**
A: Anfragen werden an Google Gemini API gesendet. Prüfen Sie Googles Datenschutz.

**F: Kann ich das Kontingent erhöhen?**
A: Ja, in `.env`: `RATE_LIMIT_REQUESTS_PER_DAY=1000`

**F: Funktioniert das auf Windows/macOS?**
A: Nicht ideal (Linux-spezifische Befehle). Am besten mit WSL2 oder Docker.

---

## 📝 Mitwirkende und Lizenz

Dieses Projekt steht unter der MIT-Lizenz. Detailsbitte in `LICENSE` lesen.

Möchten Sie beitragen? Pull Requests sind willkommen!

---

## 🎓 Nächste Schritte für Anfänger

1. **Installation abschließen**: Alle 5 Schritte befolgen
2. **Server starten**: `python -m src.main`
3. **Erste Anfrage testen**: Mit curl oder Swagger
4. **Logs überwachen**: `tail -f logs/system.log`
5. **Eigene Befehle versuchen**: Mit natürlichsprachigen Anfragen
6. **Erweiterte Nutzung**: Docker, benutzerdefinierte Befehle, Integration
7. **Best Practices lernen**: Sicherheit, API-Design, Monitoring

---

## 📚 Weiterführende Ressourcen

- [Google Gemini API Dokumentation](https://ai.google.dev/docs)
- [FastAPI Anfänger-Guide](https://fastapi.tiangolo.com/tutorial/)
- [Ubuntu Systemverwaltung](https://help.ubuntu.com/)
- [Linux Shell Befehle](https://www.linux.com/training-tutorials/)

---

**Viel Spaß bei der Nutzung von Gemini Ubuntu CLI! 🚀**