# Gemini Ubuntu CLI: Ihr Autonomer KI-Systemadministrator

[![License](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-green.svg)](https://www.python.org/)
[![Status](https://img.shields.io/badge/Status-Active-brightgreen.svg)](#)

Dies ist eine fortschrittliche Python-Anwendung, die Ihr Ubuntu-System autonom verwaltet. Angetrieben von der **Google Gemini 2.5 Flash API**, arbeitet dieses Tool als eigenständiger KI-Agent, der komplexe Ziele auf Ihrem System umsetzt, seinen Fortschritt in einem GitHub-Repository protokolliert und aus seinen Aktionen lernt.

**⚠️ Wichtiger Hinweis:** Dieses Tool ist für fortgeschrittene Anwendungsfälle konzipiert und erhält vollen `root`-Zugriff auf Ihr System. Es kann selbstständig Befehle ausführen, Software installieren und Systemeinstellungen ändern. **Verwenden Sie es nur in einer sicheren, isolierten Umgebung.**

---

## 📑 Inhaltsverzeichnis

1. [Konzept für Anfänger](#-konzept-für-anfänger)
2. [Systemanforderungen](#-systemanforderungen)
3. [Schnellstart](#-schnellstart)
4. [Installation und Konfiguration](#-installation-und-konfiguration-schritt-für-schritt)
5. [Ziele (Objectives) schreiben](#-ziele-objectives-schreiben---anfängerleitfaden)
6. [Den Agenten starten](#-den-agenten-starten)
7. [Fortschritt verfolgen](#-fortschritt-verfolgen-ihr-github-dashboard)
8. [Häufig gestellte Fragen (FAQ)](#-häufig-gestellte-fragen-faq)
9. [Tipps & Tricks](#-tipps--tricks)
10. [Fehlerbehandlung](#-fehlerbehandlung--debugging)
11. [Sicherheit](#-sicherheit-wichtiger-sicherheitshinweis)
12. [Entwicklung & Beitrag](#-entwicklung--beitrag-für-fortgeschrittene)

---

## 🎯 Konzept für Anfänger

### Wie funktioniert das Tool?

Stellen Sie sich vor, Sie geben einem erfahrenen Systemadministrator ein Ziel, anstatt ihm einzelne Befehle zu diktieren. Genau das tut dieses Tool.

#### Das Prinzip in 4 Schritten

```
┌─────────────────────────────────────────────────────────────────┐
│ 1. Sie definieren ein Ziel (Objective)                           │
│    → Markdown-Datei mit klarem, beschreibendem Ziel schreiben   │
└─────────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────────┐
│ 2. Der KI-Agent übernimmt                                        │
│    → Agent liest und versteht Ihr Ziel automatisch              │
└─────────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────────┐
│ 3. Autonome Schleife: Bewerten → Planen → Ausführen → Prüfen   │
│                                                                   │
│    Bewerten: Aktueller Systemzustand wird überprüft            │
│    ↓                                                             │
│    Planen: KI erstellt Aktionsplan (z.B. Befehle)             │
│    ↓                                                             │
│    Ausführen: Befehle werden mit root/sudo-Rechten ausgeführt  │
│    ↓                                                             │
│    Prüfen: KI bewertet, ob dem Ziel näher gekommen             │
│    ↓                                                             │
│    [Wiederholen bis Erfolgskriterien erfüllt oder max. Versuche │
└─────────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────────┐
│ 4. Protokollierung auf GitHub                                    │
│    → Jede Aktion wird automatisch dokumentiert                   │
│    → Live-Dashboard zeigt Fortschritt in Echtzeit                │
└─────────────────────────────────────────────────────────────────┘
```

#### Praktisches Beispiel

**Szenario:** Sie möchten Ihr Nginx-Webserver optimieren.

1. **Ihr Ziel definieren:**
   ```markdown
   # Objective: Nginx-Performance optimieren
   
   ## Primary Goal
   Optimiere die Nginx-Webserver-Leistung, um die Antwortzeit zu halbieren.
   
   ## Success Criteria
   - Nginx ist installiert und läuft
   - Worker-Prozesse sind auf CPU-Kerne optimiert
   - Benchmark zeigt <100ms Antwortzeit
   ```

2. **Agent startet:**
   ```
   Iteration 1:
   - Bewertung: "Nginx läuft, aber mit Standard-Einstellungen"
   - Plan: "Ich werde die nginx.conf analysieren und Worker anpassen"
   - Ausführung: "Modifiziere /etc/nginx/nginx.conf, starte Nginx neu"
   - Prüfung: "Antwortzeit ist jetzt 150ms. Nicht optimal, weitermachen."
   
   Iteration 2:
   - Plan: "Ich werde Worker-Timeout erhöhen und Caching aktivieren"
   - Ausführung: "Ändere Nginx-Cache-Settings..."
   - Prüfung: "Antwortzeit ist jetzt 85ms. Erfolgreich! ✓"
   ```

3. **Ihr Dashboard zeigt:**
   ```
   Objective: Nginx-Performance optimieren
   Status: ✅ COMPLETED
   Iterations: 2/5
   Success Rate: 100%
   ```

---

## 📋 Systemanforderungen

| Anforderung | Beschreibung | Hinweis für Anfänger | Minimum |
| :-- | :-- | :-- | :-- |
| **Betriebssystem** | Ubuntu 20.04 LTS oder neuer | Das Tool ist speziell für Ubuntu optimiert. | Ubuntu 20.04 LTS |
| **Python** | Version 3.10+ | Die Programmiersprache, in der der Agent geschrieben ist. | 3.10 |
| **Systemressourcen** | Mind. 40 GB freier Speicherplatz | Der Agent benötigt viel Platz für sein "Gedächtnis" (Kontext und Learnings). | 40 GB |
| **RAM** | Mindestens 4 GB | Benötigt für Python und Gemini-Kontextverarbeitung. | 4 GB |
| **Root-/Sudo-Zugriff** | Vollständiger Zugriff erforderlich | Der Agent muss Befehle als Administrator ausführen können. | Erforderlich |
| **Google API-Schlüssel** | Erforderlich für Gemini KI | Sie benötigen ein Google-Konto, um einen kostenlosen Schlüssel zu erhalten. | Kostenlosen API-Schlüssel generieren |
| **GitHub Token** | Erforderlich für die Protokollierung | Sie benötigen ein GitHub-Konto. | Personal Access Token |
| **Internetverbindung** | Stabil und dauerhaft | Für die Kommunikation mit der Google Gemini API und GitHub. | Erforderlich |

### System-Check durchführen

Führen Sie folgende Befehle aus, um zu überprüfen, ob Ihr System die Anforderungen erfüllt:

```bash
# Prüfe Python-Version
python3 --version        # Sollte 3.10 oder höher sein

# Prüfe freien Speicherplatz
df -h /                  # Sollte mindestens 40 GB verfügbar zeigen

# Prüfe RAM
free -h                  # Sollte mindestens 4 GB zeigen

# Prüfe sudo-Zugriff
sudo -l                  # Sollte Zugriffsrechte anzeigen

# Prüfe Internetverbindung
ping -c 1 8.8.8.8       # Sollte "1 packets received" zeigen
```

---

## 🚀 Schnellstart

Für Ungeduld Lesende: Die wichtigsten Schritte in < 5 Minuten.

```bash
# 1. Repository klonen
git clone https://github.com/philibertschlutzki/gemini_ubuntu_cli.git
cd gemini_ubuntu_cli

# 2. Virtuelle Umgebung einrichten
python3 -m venv venv
source venv/bin/activate

# 3. Abhängigkeiten installieren
pip install -r requirements.txt

# 4. .env-Datei erstellen (siehe nächster Abschnitt)
cp .env.example .env
# ⚠️ Bearbeite .env mit Deinen API-Schlüsseln!

# 5. Erstes Ziel ausführen
python -m src.cli.main objectives/template.md
```

> 💡 **Tipp:** Wenn Du Probleme hast, springe zu [Fehlerbehandlung](#-fehlerbehandlung--debugging).

---

## 🛠️ Installation und Konfiguration (Schritt-für-Schritt)

Dieser Abschnitt führt Sie detailliert durch die Installation. Folgen Sie den Schritten genau.

### Schritt 1: Repository klonen und Verzeichnis wechseln

Öffnen Sie ein Terminal und führen Sie folgende Befehle aus:

```bash
# Klone das Projekt auf deinen Computer
git clone https://github.com/philibertschlutzki/gemini_ubuntu_cli.git

# Wechsle in das Projektverzeichnis
cd gemini_ubuntu_cli

# Überprüfe, dass du im richtigen Ordner bist
pwd  # Sollte einen Pfad mit "gemini_ubuntu_cli" zeigen
ls   # Sollte README.md, requirements.txt, etc. anzeigen
```

**Was passiert hier?**
- `git clone` lädt das Projekt von GitHub auf deinen Computer
- `cd gemini_ubuntu_cli` wechselt in den Projektordner
- `pwd` ("print working directory") zeigt den aktuellen Pfad

### Schritt 2: Python-Umgebung einrichten (Virtual Environment)

Um Konflikte mit anderen Python-Projekten zu vermeiden, erstellen wir eine isolierte Umgebung:

```bash
# Erstelle eine virtuelle Umgebung im Ordner "venv"
python3 -m venv venv

# Aktiviere die virtuelle Umgebung
source venv/bin/activate

# Überprüfe, dass es funktioniert
which python  # Sollte einen Pfad mit "venv" anzeigen
```

**Hinweise:**
- Der Prompt sollte sich nun ändern und mit `(venv)` beginnen:
  ```
  (venv) user@machine:~/gemini_ubuntu_cli$
  ```
- Wenn du das Terminal schließt, musst du `source venv/bin/activate` erneut ausführen
- **Wichtig:** Führe alle nachfolgenden Befehle mit aktivierter venv aus!

### Schritt 3: Abhängigkeiten installieren

Installiere alle notwendigen Python-Pakete:

```bash
# Stelle sicher, dass du die venv aktiviert hast (Prompt sollte (venv) zeigen)
# Installiert alle Pakete aus der requirements.txt Datei
pip install -r requirements.txt

# Überprüfe, dass alles funktioniert
python -c "import google.generativeai; print('Gemini API: OK')"
```

**Was wird installiert?**

Schau dir `requirements.txt` an. Wichtigsten Pakete:
- `google-generativeai` - Für die Gemini API
- `pydantic` - Für Datenvalidierung
- `pyyaml` - Für YAML-Dateien
- `aiofiles` - Für asynchrone Dateioperationen
- `requests` - Für HTTP-Anfragen
- `pytest` - Für Tests

### Schritt 4: Google & GitHub API-Schlüssel besorgen

Dies ist der wichtigste Schritt. Der Agent benötigt zwei "Schlüssel", um zu funktionieren.

#### 4a: Google Gemini API Key

1. Gehe zu [Google AI Studio](https://aistudio.google.com/app/apikey)
2. Melde dich mit deinem Google-Konto an (erstelle ein neues Konto, falls erforderlich)
3. Klicke auf **"Create API Key"** oder **"Create new secret key"**
4. Der Schlüssel wird angezeigt (z.B. `AIzaSy...` mit etwa 40 Zeichen)
5. **Kopiere den kompletten Schlüssel** (klick auf Kopiersymbol oder Ctrl+C)
6. **Speichere ihn sicher ab** - du wirst ihn gleich brauchen

**Sicherheitshinweis:** 
- Gib diesen Schlüssel niemals an andere weiter
- Teile ihn nicht in öffentlichen Repositories
- Falls du ihn accidental leakst, lösche ihn sofort in Google AI Studio

#### 4b: GitHub Personal Access Token

1. Gehe zu [GitHub Settings → Personal Access Tokens](https://github.com/settings/tokens)
2. Klicke auf **"Generate new token"** (oder "Tokens (classic)" wenn du das siehst)
3. Gib einen Namen ein (z.B. "GeminiUbuntuAgent")
4. Wähle die **Gültigkeitsdauer**:
   - Für Tests: 7 oder 30 Tage
   - Für Produktion: 90 Tage (max. Sicherheit)
   - Oder: Kein Ablaufdatum (nicht empfohlen)
5. **Wähle unter "Repository permissions":**
   - ✅ `repo` (Full control of private and public repositories)
6. Klicke **"Generate token"** am unteren Ende
7. **Kopiere sofort den angezeigten Token** (z.B. `ghp_...`)
8. **Speichere ihn sicher ab** - du kannst ihn später nicht mehr sehen!

**Falls du den Token verlierst:** Du musst ihn in GitHub löschen und einen neuen erstellen.

#### 4c: GitHub Repository für Logs erstellen

Der Agent braucht ein Repository, um seine Logs hochzuladen:

1. Gehe zu [GitHub - New Repository](https://github.com/new)
2. Gib einen Namen ein (z.B. "gemini-agent-logs")
3. Wähle **Private** (empfohlen für Sicherheit)
4. Klick **"Create repository"**
5. Merke dir den Namen: `DEIN_BENUTZERNAME/gemini-agent-logs`

### Schritt 5: Die `.env`-Datei konfigurieren

Diese Datei enthält alle deine geheimen Informationen. Sie wird nicht auf GitHub hochgeladen.

```bash
# Erstelle eine Kopie der Vorlagedatei
cp .env.example .env

# Öffne die Datei mit einem Editor
nano .env    # oder: vim .env, oder: code .env (VS Code)
```

**Detaillierte `.env` Konfiguration mit Erklärungen:**

```ini
# ==================================
# GitHub Integration
# ==================================
# Dein GitHub Token, den du in Schritt 4b erstellt hast
# Beispiel: ghp_Axx1234567890abcdefghijklmnopqrst
GITHUB_TOKEN=ghp_DEIN_GITHUB_TOKEN_HIER

# Das GitHub-Repository, in dem der Agent seine Arbeit protokollieren soll.
# Format: "DEIN_BENUTZERNAME/DEIN_REPO_NAME"
# Beispiel: "philibertschlutzki/gemini-agent-logs"
# WICHTIG: Erstelle dieses Repository zuerst auf GitHub!
GITHUB_REPO=DEIN_BENUTZERNAME/DEIN_LOG_REPO

# Der Branch, in den geschrieben wird. "main" ist meistens richtig.
GITHUB_BRANCH=main

# Wie oft der Agent seine Logs committed und pushed (in Minuten)
# Empfehlung: 10 Minuten (damit du zeitnah Feedback hast)
AUTO_COMMIT_INTERVAL_MINUTES=10

# ==================================
# Google Gemini API
# ==================================
# Dein Google API Schlüssel aus Schritt 4a
# Beispiel: AIzaSyDxxx1234567890abcdefghijklmnopqrst
GEMINI_API_KEY=AIzaSy_DEIN_GEMINI_SCHLÜSSEL_HIER

# Das KI-Modell. Verfügbare Optionen:
# - "gemini-2.5-flash" (schnell, für einfache Aufgaben)
# - "gemini-1.5-flash-latest" (ausgewogen)
# - "gemini-1.5-pro-latest" (leistungsstark, aber teuer)
GEMINI_MODEL=gemini-2.5-flash

# Sicherheitslimit: Der Agent stoppt, wenn er mehr als diesen Betrag (in USD) kosten würde.
# Kostenlos bis ~10 Dollar pro Monat bei normaler Nutzung
# Empfehlung: 5.0 für Tests, 20.0 für produktive Nutzung
GEMINI_COST_LIMIT_USD=5.0

# Maximale Anzahl von Tokens pro Anfrage an die KI
# Ein Token ≈ 4 Zeichen. Höher = mehr Kontext, aber teuer
# Empfehlung: 100000 (100k tokens)
GEMINI_MAX_TOKENS_PER_REQUEST=100000

# ==================================
# System-Einstellungen
# ==================================
# Der Benutzer, unter dem Befehle ausgeführt werden.
# Bei Ubuntu Cloud-Instanzen ist das meistens "ubuntu"
# Bei lokalen Systemen kann es "root" oder dein Benutzername sein
SYSTEM_USER=ubuntu

# Speicherlimit für den Agent (in GB)
# Je höher, desto mehr Kontext kann er behalten (kostet mehr)
MEMORY_LIMIT_GB=40

# Verzeichnisse für Logs und Snapshots
# Empfehlung: Wie vorgegeben lassen
LOG_DIRECTORY=./logs
SNAPSHOT_DIRECTORY=./snapshots
RUNS_DIRECTORY=./runs

# ==================================
# Execution Settings (Fortgeschrittene)
# ==================================
# Erlaube dem Agenten die Nutzung von sudo. 
# true = Agent kann sudo-Befehle ausführen (empfohlen)
SUDO_ENABLED=true

# Erlaube dem Agenten die Nutzung von root.
# true = Agent kann echte root-Befehle ausführen
ROOT_ENABLED=true

# ==================================
# Logging
# ==================================
# Detailliertheitsgrad der Logs
# Optionen: DEBUG (sehr ausführlich), INFO (normal), ERROR (nur Fehler)
LOG_LEVEL=INFO
```

**Speichern und Überprüfen:**

```bash
# Speichern: Ctrl+O, Enter, Ctrl+X (wenn nano)

# Überprüfe, dass die .env-Datei richtig gespeichert wurde
cat .env | head -20  # Zeige die erste 20 Zeilen

# ⚠️ WICHTIG: Überprüfe, dass keine langen Zeilen abgeschnitten sind
# Falls du Fehler siehst, edit die Datei erneut
```

---

## 📖 Ziele (Objectives) schreiben - Anfängerleitfaden

Der Agent wird durch Markdown-Dateien gesteuert. Diese Dateien definieren, was der Agent tun soll.

### Wo finde ich Vorlagen?

Im Verzeichnis `objectives/` gibt es eine `template.md`-Datei. Diese ist dein Ausgangspunkt.

```bash
# Wechsle in das objectives-Verzeichnis
cd objectives/

# Liste vorhandene Dateien
ls -la

# Kopiere die Vorlage, um ein neues Ziel zu erstellen
cp template.md mein-erstes-ziel.md
```

### Struktur einer Objective-Datei

Öffne `mein-erstes-ziel.md` mit einem Editor:

```bash
nano mein-erstes-ziel.md
```

**Hier ist die komplette Struktur mit Erklärungen:**

```markdown
# Objective: System aktualisieren und htop installieren
^^^^^^^^^^ ^^^^^^ Kurzer, prägnanter Titel deines Ziels

## Primary Goal
Hier schreibst du **klar und deutlich**, was der Agent tun soll.
Der Agent wird dies analysieren und einen Plan erstellen.

**Beispiele:**
- "Installiere den Nginx Webserver und konfiguriere ihn, um auf Port 80 zu lauschen."
- "Aktualisiere das gesamte System mit apt upgrade und installiere htop."
- "Überprüfe und optimiere die Sicherheitseinstellungen für SSH."

**Schreibtipps:**
- Sei spezifisch und konkret (nicht "mache das System schneller" sondern "reduziere Boot-Zeit auf <30 Sekunden")
- Verwende Fachbegriffe (der Agent versteht Linux gut)
- Ein Ziel pro Datei (komplexe Ziele in mehrere Dateien aufteilen)

## Success Criteria
Dies sind die **Erfolgskriterien**. Der Agent prüft diese nach jeder Iteration.
Wenn alle erfüllt sind, ist das Ziel erreicht.

**Format:** Eine Bullet-Liste mit messbaren Kriterien

**Beispiel:**
- Das System meldet nach "apt upgrade", dass keine weiteren Pakete zum Aktualisieren vorhanden sind.
- Der Befehl "htop --version" wird erfolgreich ausgeführt und gibt eine Versionsnummer zurück.
- Der Befehl "which htop" gibt einen Pfad zurück (z.B. /usr/bin/htop).
- Die Datei /usr/bin/htop existiert und ist ausführbar ("ls -la /usr/bin/htop" zeigt Ergebnisse).

**Schreibtipps:**
- Verwende shell-Befehle, die der Agent überprüfen kann
- Sei messbar und überprüfbar ("htop funktioniert" ist nicht messbar, "htop --version zeigt v3.x.x" schon)
- 3-5 Kriterien sind meistens ausreichend

## Configuration
Hier stellst du die Ausführungs-Parameter für dieses Ziel ein.

```yaml
max_iterations: 5
# Maximale Anzahl von Plan-Ausführen-Bewertungs-Zyklen.
# Der Agent stoppt automatisch, wenn erreicht (auch wenn Ziel nicht erfüllt).
# Empfehlung: 3-5 für einfache Ziele, bis 10 für komplexe

command_timeout: 600
# Zeitlimit für JEDEN Linux-Befehl in Sekunden (hier: 10 Minuten).
# Falls ein Befehl länger dauert, wird er abgebrochen.
# Für Datei-Downloads: erhöhen auf 1200 (20 Minuten)
# Für schnelle Befehle: 60-180 Sekunden OK

log_level: "INFO"
# Detailliertheitsgrad von Logs zu diesem Ziel.
# Optionen: DEBUG (alles), INFO (normal), ERROR (nur Probleme)
# Tipp: DEBUG für Fehlerbehebung, INFO für normal
```

## Dependencies
Hier listest du **Abhängigkeiten** auf - andere Objectives, die vorher erfüllt sein müssen.

```yaml
# Format: Liste von Objective-Dateinamen (ohne .md-Suffix)
depends_on: []
# Leere Liste = keine Abhängigkeiten

# Beispiel mit Abhängigkeiten:
depends_on:
  - system-update
  - security-setup
# Das bedeutet: "system-update.md" und "security-setup.md" müssen erfolgreich sein,
# bevor dieses Ziel gestartet wird.
```

## Tags
Schlagwörter zur besseren Organisation deiner Ziele.

```yaml
tags:
  - system
  - update
  - maintenance
# Tags helfen dir, Ziele später zu filtern und zu organisieren.
# Verwende konsistente Tags (z.B. "security", "optimization", "installation")
```

```

### Beispiel-Objectives

#### Beispiel 1: Einfaches Ziel - Paket installieren

```markdown
# Objective: htop installieren

## Primary Goal
Installiere das Tool "htop" auf dem System. htop ist ein interaktiver Prozessmonitor für Linux.

## Success Criteria
- Der Befehl `which htop` gibt `/usr/bin/htop` zurück
- Der Befehl `htop --version` kann ausgeführt werden
- Das Paket erscheint in `dpkg -l | grep htop`

## Configuration
max_iterations: 3
command_timeout: 300
log_level: "INFO"

## Dependencies
depends_on: []

## Tags
tags: ["installation", "monitoring"]
```

#### Beispiel 2: Mittleres Ziel - Konfiguration anpassen

```markdown
# Objective: SSH-Sicherheit verschärfen

## Primary Goal
Härtung der SSH-Sicherheit durch Deaktivierung von Passwort-Login,
Beschränkung auf SSH-Keys und Änderung des Standard-Ports.

## Success Criteria
- PermitRootLogin ist auf "no" gesetzt in /etc/ssh/sshd_config
- PasswordAuthentication ist auf "no" gesetzt
- Der SSH-Service kann erfolgreich neu gestartet werden
- SSH lauscht auf Port 2222 (oder einem konfigurierten Custom-Port)
- Eine bestehende SSH-Verbindung kann sich immer noch authentifizieren

## Configuration
max_iterations: 5
command_timeout: 120
log_level: "DEBUG"

## Dependencies
depends_on: []

## Tags
tags: ["security", "ssh", "hardening"]
```

#### Beispiel 3: Komplexes Ziel - Service-Installation und Konfiguration

```markdown
# Objective: Docker installieren und konfigurieren

## Primary Goal
Installiere Docker und Docker-Compose, konfiguriere Benutzer-Permissions,
und stelle sicher, dass ein Test-Container erfolgreich läuft.

## Success Criteria
- Docker ist installiert: `docker --version` gibt v20+ zurück
- Docker-Compose ist installiert: `docker-compose --version` funktioniert
- Der aktuelle Benutzer kann Docker-Befehle ohne sudo ausführen
- Der Docker-Daemon läuft und ist erreichbar: `docker ps` funktioniert
- Ein Test-Image (z.B. "hello-world") kann erfolgreich ausgeführt werden

## Configuration
max_iterations: 7
command_timeout: 600
log_level: "INFO"

## Dependencies
depends_on:
  - system-update

## Tags
tags: ["docker", "containerization", "infrastructure"]
```

### Best Practices beim Ziel-Schreiben

| Best Practice | Beispiel ✅ | Schlecht ❌ |
| --- | --- | --- |
| **Sei spezifisch** | "Installiere nginx v1.24" | "Installiere einen Webserver" |
| **Nutze messbare Kriterien** | "htop --version zeigt v3.x.x" | "htop funktioniert" |
| **Ein Ziel pro Datei** | 3 separate Dateien für 3 Ziele | 1 Datei mit 5 Zielen |
| **Shell-Befehle für Überprüfung** | `dpkg -l grep nginx` | "Das Paket sollte installiert sein" |
| **Realistische Iterationen** | `max_iterations: 5` | `max_iterations: 50` |
| **Dependencies nutzen** | `depends_on: [system-update]` | Keine Dependencies für abhängige Ziele |

---

## 🏃 Den Agenten starten

Nachdem alles konfiguriert ist, kannst du den Agenten starten.

### Voraussetzungen überprüfen

Vor dem Start:

```bash
# 1. Du bist im Hauptverzeichnis gemini_ubuntu_cli
pwd  # Sollte .../gemini_ubuntu_cli enden

# 2. Deine venv ist aktiviert
echo $VIRTUAL_ENV  # Sollte einen Pfad mit "venv" anzeigen

# 3. Die .env-Datei ist konfiguriert
cat .env | grep GITHUB_TOKEN  # Sollte einen Token zeigen (nicht leer)
cat .env | grep GEMINI_API_KEY  # Sollte einen API-Key zeigen

# 4. Ein Objective existiert
ls objectives/  # Sollte mindestens ein .md-File zeigen
```

### Option 1: Ein einzelnes Ziel ausführen

Wenn du ein spezifisches Ziel testen möchtest:

```bash
# Stelle sicher, dass du im Hauptverzeichnis "gemini_ubuntu_cli" bist
pwd

# Starten Sie den Agenten mit dem Pfad zu Ihrer Zieldatei
python -m src.cli.main objectives/mein-erstes-ziel.md
```

**Was passiert dann:**
1. Der Agent liest deine Zieldatei
2. Der Agent beginnt seine Schleife (Bewerten → Planen → Ausführen → Prüfen)
3. Du siehst Live-Log-Ausgaben im Terminal
4. Nach jeder Iteration wird ein Update zu GitHub gepusht
5. Der Agent stoppt, wenn die Success Criteria erfüllt sind oder max_iterations erreicht

### Option 2: Alle Ziele nacheinander ausführen

Wenn du mehrere Ziele hast und diese in Reihenfolge ausführen möchtest:

```bash
# Der Agent arbeitet alle .md-Dateien im objectives/-Verzeichnis ab
# und berücksichtigt dabei die depends_on-Abhängigkeiten
python -m src.cli.main run-all
```

**Ablauf:**
1. Der Agent analysiert alle Objectives und deren Dependencies
2. Er sortiert sie in die richtige Reihenfolge
3. Er führt sie nacheinander aus
4. Wenn ein Objective fehlschlägt, stoppt der Agent (Abhängigkeiten werden berücksichtigt)

### Live-Monitoring während der Ausführung

**Im Terminal:**
```
[2025-12-11 19:25:42] Agent started
[2025-12-11 19:25:45] Objective: mein-erstes-ziel.md
[2025-12-11 19:25:48] Status: Evaluating current state...
[2025-12-11 19:25:52] Executing: apt update
[2025-12-11 19:26:05] Result: OK
[2025-12-11 19:26:08] Checking success criteria...
[2025-12-11 19:26:10] Criteria met: 2/3
[2025-12-11 19:26:12] Iteration 1 complete. Continuing...
```

**Im GitHub-Repository (aktualisiert alle 10 Minuten):**
- Öffne dein Log-Repository (`GITHUB_REPO` aus .env)
- Schau dir `dashboard.md` an - Live-Übersicht aller Ziele
- Schau dir `runs/` → `status.md` an - Detaillierte Logs

### Stoppen und Fortsetzen

```bash
# Zum Beenden: Ctrl+C im Terminal drücken
# Der Agent speichert seinen Status und kann später fortgesetzt werden

# Später fortsetzen:
python -m src.cli.main objectives/mein-erstes-ziel.md --resume
```

---

## 📊 Fortschritt verfolgen: Ihr GitHub Dashboard

Der wahre Fortschritt wird in dem GitHub-Repository sichtbar, das Sie in der `.env`-Datei konfiguriert haben. Der Agent pusht automatisch Updates.

### Das Log-Repository verstehen

**Struktur:**
```
gemini-agent-logs/                 # Dein Log-Repository
├── README.md                       # Übersicht
├── dashboard.md                    # Live-Dashboard (wichtigst!)
├── audit.log                       # Sicherheitstrail
├── runs/                           # Alle Ausführungen
│   ├── run_001_2025-12-11_19-25/   # Erste Ausführung
│   │   ├── status.md               # Detaillierte Logs
│   │   ├── error.log               # Fehler (falls vorhanden)
│   │   └── artifacts/              # Generierte Dateien
│   └── run_002_2025-12-11_20-15/   # Zweite Ausführung
│       └── status.md
├── learnings/                      # Gelernte Lösungen
│   ├── successful_patterns.md      # Was funktioniert hat
│   └── failed_approaches.md        # Was nicht funktioniert hat
└── snapshots/                      # System-Zustand-Snapshots
    └── 2025-12-11_19-25.json       # Systemzustand zu bestimmten Zeiten
```

### Dashboard.md - Die Hauptübersicht

Dies ist deine **wichtigste Datei**. Sie wird automatisch aktualisiert:

```markdown
# Execution Dashboard

## Current Status
- **Last Update:** 2025-12-11 19:30 UTC
- **Active Objectives:** 1 running, 0 completed
- **Success Rate:** 67% (2 of 3 completed)
- **Total Iterations:** 12/50

## Running Objectives

### 1. mein-erstes-ziel (Iteration 2/5)
- Status: 🟡 RUNNING
- Progress: 40%
- Next Action: "Install package 'htop' using apt"
- ETA: 5 minutes remaining
- [View Full Logs](runs/run_001_2025-12-11_19-25/status.md)

## Completed Objectives

### ✅ system-update (Completed in 8 minutes)
- Iterations: 2/5
- Success Criteria Met: 3/3
- Final Status: SUCCESS

### ✅ security-baseline (Completed in 15 minutes)
- Iterations: 4/5
- Success Criteria Met: 5/5
- Final Status: SUCCESS

## Failed Objectives

None yet.

## Recent Logs

[Latest 10 log entries...]
```

### Status.md - Detaillierte Logs

In jedem `runs/run_XXX/status.md` findest du:

```markdown
# Run Status: mein-erstes-ziel

## Objective Details
- Name: mein-erstes-ziel
- Started: 2025-12-11 19:25:42 UTC
- Current Iteration: 2/5
- Elapsed Time: 5 minutes

## Primary Goal
System aktualisieren und htop installieren

## Success Criteria Status

✅ Criterion 1: apt upgrade zeigt keine weiteren Pakete
   └─ Status: PASSED
   └─ Check: apt list --upgradable | grep -v "^Listing"
   └─ Result: Nichts zu upgradeable Pakete gefunden

❌ Criterion 2: htop --version funktioniert
   └─ Status: FAILED
   └─ Check: htop --version
   └─ Result: Command not found

⏳ Criterion 3: which htop gibt Pfad zurück
   └─ Status: PENDING
   └─ Reason: Hängt von Criterion 2 ab

## Iteration History

### Iteration 1 (19:25:50)
**Evaluation:**
- Systemzustand: Ubuntu 22.04, htop nicht installiert
- Benötigte Pakete: 5

**Plan:**
- Führe 'apt update' aus
- Führe 'apt upgrade -y' aus

**Execution:**
- 19:25:52: apt update [OK] (Took 8s)
- 19:26:05: apt upgrade -y [OK] (Took 13s)

**Assessment:**
- 1 of 3 criteria passed
- Next iteration needed

### Iteration 2 (19:26:10)
**Plan:**
- Führe 'apt install htop -y' aus

**Execution:**
- 19:26:12: apt install htop -y [RUNNING...]
```

### Error.log - Fehlerbehandlung

Falls Fehler auftreten, findest du sie hier:

```
[2025-12-11 19:27:30] ERROR: Command 'apt install invalid-package' failed
[2025-12-11 19:27:30] Return code: 100
[2025-12-11 19:27:30] Error message: E: Unable to locate package invalid-package
[2025-12-11 19:27:31] Attempt: 1/5
[2025-12-11 19:27:31] Recovery: Trying alternative package name...
```

### Learnings - Wissensdatenbank

Nach mehreren erfolgreichen Runs speichert der Agent gelernte Muster:

```markdown
# Successful Patterns

## Pattern 1: Ubuntu Package Installation
When installing packages:
1. Always run 'apt update' first
2. Use '-y' flag to skip confirmations
3. Verify with 'dpkg -l | grep package-name'

## Pattern 2: Service Restart
After configuration changes:
1. Use 'systemctl daemon-reload'
2. Then 'systemctl restart service-name'
3. Verify: 'systemctl status service-name'
```

---

## ❓ Häufig gestellte Fragen (FAQ)

### Installation & Setup

**F: Wo bekomme ich den Google Gemini API Key?**
A: Gehe zu https://aistudio.google.com/app/apikey und erstelle einen kostenlosen API Key. Der Service ist kostenlos bis zu einem bestimmten Limit.

**F: Wie erstelle ich einen GitHub Token?**
A: Gehe zu https://github.com/settings/tokens, klick "Generate new token" und gib Zugriff auf dein Repository. Speichere den Token sofort - du kannst ihn später nicht mehr sehen!

**F: Was passiert, wenn ich die venv nicht aktiviere?**
A: Dann werden die Pakete nicht korrekt gefunden. Du wirst Python-Fehler bekommen. Immer `source venv/bin/activate` vor dem Start ausführen.

**F: Kann ich das auf Windows oder macOS verwenden?**
A: Nein, das Tool ist speziell für Ubuntu Linux. Es nutzt Linux-spezifische Befehle (apt, systemctl, etc.).

### Objectives & Goals

**F: Wie schreibe ich gute Erfolgskriterien?**
A: Erfolgskriterien sollten sein:
- Überprüfbar mit shell-Befehlen (z.B. `which htop`)
- Objektiv, nicht subjektiv
- 3-5 Kriterien pro Ziel
- Konkret, nicht vage

**F: Was bedeutet "max_iterations"?**
A: Das ist die maximale Anzahl von Plan-Ausführen-Bewertungs-Zyklen. Der Agent stoppt, wenn erreicht (auch wenn das Ziel nicht erfüllt ist). Für einfache Ziele: 3-5, für komplexe: bis 10.

**F: Können Objectives voneinander abhängig sein?**
A: Ja! Nutze das `depends_on`-Feld. Z.B. `depends_on: [system-update]` bedeutet, dass system-update.md vor diesem Ziel erfolgreich sein muss.

### Ausführung

**F: Wie starte ich den Agenten?**
A: `python -m src.cli.main objectives/mein-ziel.md`
Für alle Ziele: `python -m src.cli.main run-all`

**F: Kann ich den Agenten unterbrechen und später fortsetzen?**
A: Ja, Ctrl+C zum Beenden. Später mit `--resume` fortsetzen (wenn implementiert).

**F: Wie oft wird das Log-Repository aktualisiert?**
A: Standardmäßig alle 10 Minuten (konfigurierbar via `AUTO_COMMIT_INTERVAL_MINUTES`).

### Sicherheit

**F: Was macht der Agent genau mit meinem System?**
A: Er führt Linux-Befehle aus, die du in den Objectives definierst. Mit root/sudo-Zugriff kann er:
- Pakete installieren/aktualisieren
- Konfigurationsdateien ändern
- Dateien löschen
- Services starten/stoppen
- ALLES machen, was root kann

**F: Ist es sicher, den API-Key in .env zu speichern?**
A: .env ist in .gitignore und wird nicht hochgeladen. Aber: Wenn dein Computer kompromittiert wird, ist der Key sichtbar. Nutze keine kritischen Keys in unsicheren Umgebungen.

**F: Was sind die Kosten?**
A: Google Gemini hat ein kostenloses Kontingent. Nach Überschreitung: ~$0.075 pro Million Input-Tokens, ~$0.30 pro Million Output-Tokens. Für normale Nutzung: <$1/Monat.

---

## 💡 Tipps & Tricks

### Debug-Modus aktivieren

Für detaillierte Logs beim Testing:

```bash
# In .env setzen
LOG_LEVEL=DEBUG

# Dann den Agenten normal starten
python -m src.cli.main objectives/test.md
```

### Kleine Ziele zum Testen

Starten Sie mit einfachen Objectives:

```markdown
# Objective: System-Uhrzeit anzeigen

## Primary Goal
Zeige die aktuelle Systemzeit an.

## Success Criteria
- Der Befehl 'date' kann ausgeführt werden
- Die Ausgabe enthält ein Datum im Format: "Day Month DD HH:MM:SS"

## Configuration
max_iterations: 2
command_timeout: 30
log_level: "DEBUG"

## Dependencies
depends_on: []

## Tags
tags: ["test", "basic"]
```

### Multiple Objectives parallel (Advanced)

```bash
# Starte Ziel 1 in Terminal 1
python -m src.cli.main objectives/goal1.md

# Starte Ziel 2 in Terminal 2 (falls der Agent dies unterstützt)
python -m src.cli.main objectives/goal2.md
```

### GitHub Actions Integration (Advanced)

Starte den Agenten automatisch via Cron:

```bash
# In .github/workflows/agent.yml
name: Auto Agent
on:
  schedule:
    - cron: '0 2 * * *'  # Täglich um 02:00 UTC
jobs:
  run-agent:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - run: python -m src.cli.main run-all
```

---

## 🔧 Fehlerbehandlung & Debugging

### Häufige Fehler und Lösungen

#### Fehler 1: "ModuleNotFoundError: No module named 'google'"

**Problem:** Abhängigkeiten nicht installiert.

**Lösung:**
```bash
# Stelle sicher, dass venv aktiv ist
source venv/bin/activate

# Neu installieren
pip install -r requirements.txt

# Überprüfen
python -c "import google.generativeai; print('OK')"
```

#### Fehler 2: "GEMINI_API_KEY not found in environment"

**Problem:** .env-Datei nicht konfiguriert oder nicht gefunden.

**Lösung:**
```bash
# Überprüfe, dass .env existiert
ls -la .env

# Überprüfe, dass der Key gesetzt ist
cat .env | grep GEMINI_API_KEY

# Überprüfe, dass die .env im richtigen Verzeichnis ist
pwd  # Sollte .../gemini_ubuntu_cli sein
```

#### Fehler 3: "GitHub API Error: 401 Unauthorized"

**Problem:** GitHub Token ungültig oder abgelaufen.

**Lösung:**
```bash
# Überprüfe den Token in .env
cat .env | grep GITHUB_TOKEN

# Falls falsch, gehe zu https://github.com/settings/tokens
# Erstelle einen neuen Token und aktualisiere .env

# Teste den Token
curl -H "Authorization: token ghp_DEIN_TOKEN" https://api.github.com/user
```

#### Fehler 4: "Permission denied" bei Root-Befehlen

**Problem:** Agent hat keine sudo/root-Rechte.

**Lösung:**
```bash
# Überprüfe, dass SUDO_ENABLED=true in .env
cat .env | grep SUDO_ENABLED

# Überprüfe deine Sudo-Rechte
sudo -l

# Falls du den Agenten als root starten musst
sudo python -m src.cli.main objectives/test.md
```

#### Fehler 5: "Command 'apt' not found"

**Problem:** Nicht auf Ubuntu, oder apt nicht installiert.

**Lösung:**
```bash
# Überprüfe das OS
lsb_release -a

# Das Tool funktioniert nur auf Ubuntu/Debian
# Nutze es auf Ubuntu 20.04 LTS oder neuer
```

### Debug-Techniken

#### Technik 1: Detaillierte Logs

```bash
# In .env setzen
LOG_LEVEL=DEBUG

# Dann normal starten
python -m src.cli.main objectives/test.md 2>&1 | tee debug.log

# Logs später analysieren
cat debug.log | grep ERROR
```

#### Technik 2: Manueller Test eines Befehls

Vor dem Agent-Start manuell testen:

```bash
# Teste, ob apt funktioniert
apt update
apt list --upgradable

# Teste, ob sudo funktioniert
sudo whoami  # Sollte "root" zurückgeben

# Teste, ob dein Ziel-Befehl funktioniert
which python3
python3 --version
```

#### Technik 3: Logs auf GitHub überprüfen

```bash
# Öffne dein Log-Repository
https://github.com/DEIN_BENUTZERNAME/gemini-agent-logs

# Schau dir dashboard.md an
# Schau dir runs/run_xxx/status.md an
# Schau dir runs/run_xxx/error.log an
```

### Performance-Probleme

**Agent ist sehr langsam:**
```bash
# Reduziere max_iterations
max_iterations: 2  # Statt 5

# Reduziere GEMINI_MAX_TOKENS_PER_REQUEST
GEMINI_MAX_TOKENS_PER_REQUEST=50000  # Statt 100000

# Nutze ein schnelleres Modell
GEMINI_MODEL=gemini-2.5-flash  # Statt pro
```

**Kosten sind zu hoch:**
```bash
# Nutze ein billigeres Modell
GEMINI_MODEL=gemini-2.5-flash

# Reduziere GEMINI_MAX_TOKENS_PER_REQUEST
GEMINI_MAX_TOKENS_PER_REQUEST=50000

# Überwache mit GEMINI_COST_LIMIT_USD
GEMINI_COST_LIMIT_USD=5.0  # Agent stoppt, wenn überschritten
```

---

## 🔐 Sicherheit: Wichtiger Sicherheitshinweis

Dieses Tool ist **kein Spielzeug**. Es agiert autonom mit den höchsten Systemprivilegien.

### ⚠️ Kritische Sicherheitsrisiken

#### 1. Vollständiger Root-Zugriff

```
❌ Der Agent kann ALLES machen:
- Beliebige Befehle mit root-Rechten ausführen
- Jede Datei löschen (auch kritische Systemdateien)
- Das System neu starten oder herunterfahren
- Benutzer hinzufügen/entfernen
- Firewall-Regeln ändern
```

#### 2. Autonome Entscheidungen

```
❌ Der Agent trifft Entscheidungen basierend auf der KI:
- KI kann Fehler machen
- KI kann falsch interpretieren
- KI kann unvorhergesehene Aktionen durchführen
```

#### 3. Keine Whitelists oder Sicherheitsabfragen

```
❌ Es gibt:
- Keine Genehmigungsmechanismen
- Keine Befehls-Whitelists
- Keine Sicherheitsabfragen
- Keine Rollback-Mechanismen
```

### ✅ Sicherungs-Checkliste

**MUSS-Anforderungen:**
- [ ] Nutze das Tool **NUR auf isolierten Systemen** (dedizierte Server, VMs)
- [ ] Nutze das Tool **NIE auf Produktionssystemen** mit wichtigen Daten
- [ ] Erstelle einen **Backup vor der Nutzung** (Full System Backup)
- [ ] Nutze einen **dedizierten Benutzer** mit minimalen Rechten (nicht dein primärer Benutzer)
- [ ] **Begrenzte Cloud-Kosten** mit `GEMINI_COST_LIMIT_USD`
- [ ] **Audit Logs** überprüfen (`audit.log` in deinem Log-Repository)

**SOLLTE-Anforderungen:**
- [ ] Nutze einen **Sandboxed Environment** (Docker Container, Firewall)
- [ ] **Überprüfe jedes Objective** vor dem Ausführen
- [ ] **Monitore die Ausführung** in Echtzeit
- [ ] **Begrenzte Internetverbindung** (nur zu notwendigen Services)
- [ ] **Regelmäßige Überprüfung** der GitHub Logs

### Richtlinien für sichere Nutzung

1. **Environment-Isolation:**
   ```bash
   # Nutze VM oder dedizierter Server
   # Nicht auf deinem persönlichen Computer
   # Nicht mit wichtigen Systemdateien
   ```

2. **Begrenzte Befugnisse:**
   ```ini
   # Nutze SUDO_ENABLED=false wenn möglich
   # Verwende einen User ohne Root-Rechte
   # Minimiere GEMINI_MAX_TOKENS_PER_REQUEST
   ```

3. **Monitoring:**
   ```bash
   # Überwache den Agent während der Ausführung
   tail -f logs/*.log
   
   # Überprüfe GitHub Logs regelmäßig
   # Kontrolliere die Befehle, die der Agent plant
   ```

4. **Backup & Recovery:**
   ```bash
   # Vor jedem großen Objective ein Backup machen
   # Wissen, wie man das System wiederherstellt
   # Snapshot vor/nach Ausführung erstellen
   ```

### Datenschutz & Privatsphäre

- **Deine Objectives werden zu Google Gemini gesendet** (für KI-Analyse)
- **Deine Systemzustände werden zu GitHub gepusht** (für Logging)
- **API-Keys werden lokal gespeichert** (in .env, nicht hochgeladen)
- **Überprüfe deine Objectives auf sensible Daten** (Passwörter, IPs, etc.)

### Haftungsausschluss

**Der Autor und die Entwickler dieses Tools übernehmen KEINE Haftung für:**
- Schäden am System
- Datenverlust
- Sicherheitsverstöße
- Unbefugte Zugriffe
- Missbrauch des Tools
- Unerwartete Kosten (Google/GitHub)

**Nutze dieses Tool auf eigenes Risiko!**

---

## 👨‍💻 Entwicklung & Beitrag (Für Fortgeschrittene)

### Projektstruktur

```
gemini_ubuntu_cli/
├── src/                          # Hauptquellcode
│   ├── ai/                       # KI-Integration (Gemini API)
│   ├── cli/                      # Befehlszeilenschnittstelle
│   ├── core/                     # Kern-Logik (Agent-Schleife)
│   ├── execution/                # Befehlsausführung (subprocess, bash)
│   ├── learning/                 # Lernmodul (Pattern-Speicherung)
│   ├── reporting/                # Report-Generierung (Dashboard, logs)
│   └── shared/                   # Geteilte Utilities
├── objectives/                   # User-Objectives (Markdown)
├── tests/                        # Unit & Integration Tests
├── scripts/                      # Hilfsskripte
├── config/                       # Konfigurationsdateien
├── requirements.txt              # Python-Abhängigkeiten
├── README.md                     # Diese Datei
├── LICENSE                       # MIT License
├── .env.example                  # Umgebungsvariablen-Vorlage
└── .gitignore                    # Git-Ignorierungsregeln
```

### Lokale Entwicklung

```bash
# Clone mit SSH (für Contributors)
git clone git@github.com:philibertschlutzki/gemini_ubuntu_cli.git
cd gemini_ubuntu_cli

# Erstelle einen Feature-Branch
git checkout -b feature/dein-feature

# Installiere in Edit-Modus (für Entwicklung)
pip install -e .

# Führe Tests aus
pytest

# Commit und Push
git add .
git commit -m "feat: describe your change"
git push origin feature/dein-feature

# Erstelle einen Pull Request auf GitHub
```

### Tests schreiben

```bash
# Tests ausführen
pytest

# Mit Coverage
pytest --cov=src

# Spezifische Test-Datei
pytest tests/test_core.py -v
```

---

## 📞 Support & Community

- **Issues:** [GitHub Issues](https://github.com/philibertschlutzki/gemini_ubuntu_cli/issues)
- **Discussions:** [GitHub Discussions](https://github.com/philibertschlutzki/gemini_ubuntu_cli/discussions)
- **Documentation:** [README.md](README.md) (diese Datei)

---

## 📄 Lizenz

Dieses Projekt ist unter der [MIT License](LICENSE) lizenziert.

---

## 🙏 Danksagungen

- Google Gemini API für die KI-Funktionalität
- GitHub für die Hosting- und Integration-Services
- Ubuntu Community für das zuverlässige Betriebssystem

---

**Letzte Aktualisierung:** Dezember 2025

**Version:** 1.0.0-complete-guide

🚀 **Viel Erfolg mit Ihrem KI-Systemadministrator!**
