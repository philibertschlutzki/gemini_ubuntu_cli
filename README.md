# Gemini Ubuntu CLI: Ihr Autonomer KI-Systemadministrator

Dies ist eine fortschrittliche Python-Anwendung, die Ihr Ubuntu-System autonom verwaltet. Angetrieben von der **Google Gemini 2.5 Flash API**, arbeitet dieses Tool als eigenständiger KI-Agent, der komplexe Ziele auf Ihrem System umsetzt, seinen Fortschritt in einem GitHub-Repository protokolliert und aus seinen Aktionen lernt.

**Wichtiger Hinweis:** Dieses Tool ist für fortgeschrittene Anwendungsfälle konzipiert und erhält vollen `root`-Zugriff auf Ihr System. Es kann selbstständig Befehle ausführen, Software installieren und Systemeinstellungen ändern. **Verwenden Sie es nur in einer sicheren, isolierten Umgebung.**

## 🎯 Wie funktioniert das? (Das Konzept für Anfänger)

Stellen Sie sich vor, Sie geben einem erfahrenen Systemadministrator ein Ziel, anstatt ihm einzelne Befehle zu diktieren. Genau das tut dieses Tool.

1. **Sie definieren ein Ziel (Objective):** Sie schreiben eine einfache Markdown-Datei (`.md`), in der Sie Ihr Ziel beschreiben. Zum Beispiel: *"Optimiere die Nginx-Webserver-Leistung, um die Antwortzeit zu halbieren."*
2. **Der KI-Agent übernimmt:** Sie starten den Agenten mit dieser Zieldatei. Er liest und versteht Ihr Ziel.
3. **Planen, Ausführen, Bewerten (Der Loop):**
    * **Bewerten:** Der Agent prüft den aktuellen Zustand Ihres Systems.
    * **Planen:** Er nutzt die Gemini-KI, um einen Aktionsplan zu erstellen (z. B. "Ich werde zuerst die Nginx-Konfiguration analysieren, dann die Worker-Prozesse anpassen.").
    * **Ausführen:** Er führt die notwendigen Linux-Befehle mit `sudo`/`root`-Rechten aus.
    * **Prüfen:** Nach der Ausführung bewertet er mithilfe der KI, ob er dem Ziel näher gekommen ist.
    * **Wiederholen:** Er wiederholt diesen Zyklus, bis die in Ihrer Zieldatei definierten Erfolgskriterien erfüllt sind.
4. **Protokollierung auf GitHub:** Der Agent dokumentiert jeden Schritt, jede Entscheidung und jeden Fehler, indem er seinen Status automatisch in ein von Ihnen festgelegtes GitHub-Repository hochlädt. Ein Live-Dashboard zeigt Ihnen jederzeit den Fortschritt.

***

## 📋 Systemanforderungen

| Anforderung | Beschreibung | Hinweis für Anfänger |
| :-- | :-- | :-- |
| **Betriebssystem** | Ubuntu 20.04 LTS oder neuer | Das Tool ist für Ubuntu optimiert. |
| **Python** | Version 3.10+ | Die Programmiersprache, in der der Agent geschrieben ist. |
| **Systemressourcen** | Mind. 40 GB freier Speicherplatz | Der Agent benötigt viel Platz für sein "Gedächtnis" (Kontext und Learnings). |
| **Root-/Sudo-Zugriff** | Vollständiger Zugriff erforderlich | Der Agent muss Befehle als Administrator ausführen können. |
| **Google API-Schlüssel** | Erforderlich für Gemini KI | Sie benötigen ein Google-Konto, um einen kostenlosen Schlüssel zu erhalten. |
| **GitHub Token** | Erforderlich für die Protokollierung | Sie benötigen ein GitHub-Konto. |
| **Internetverbindung** | Stabil und dauerhaft | Für die Kommunikation mit der Google Gemini API. |


***

## 🚀 Installation und Konfiguration (Schritt-für-Schritt)

Folgen Sie diesen Schritten exakt, um den Agenten startklar zu machen.

### Schritt 1: Repository klonen und Verzeichnis wechseln

Öffnen Sie ein Terminal und führen Sie folgende Befehle aus:

```bash
# Klone das Projekt auf deinen Computer
git clone https://github.com/philibertschlutzki/gemini_ubuntu_cli.git

# Wechsle in das Projektverzeichnis
cd gemini_ubuntu_cli
```


### Schritt 2: Python-Umgebung einrichten

Um Konflikte mit anderen Python-Projekten zu vermeiden, erstellen wir eine isolierte Umgebung.

```bash
# Erstelle eine virtuelle Umgebung im Ordner "venv"
python3 -m venv venv

# Aktiviere die virtuelle Umgebung
source venv/bin/activate
```

Ihr Terminal-Prompt sollte sich nun ändern und `(venv)` am Anfang anzeigen.

### Schritt 3: Abhängigkeiten installieren

Installieren Sie alle notwendigen Python-Pakete mit einem einzigen Befehl:

```bash
# Installiert alle Pakete aus der requirements.txt Datei
pip install -r requirements.txt
```


### Schritt 4: GitHub \& Google API-Schlüssel besorgen

Dies ist der wichtigste Schritt. Der Agent benötigt zwei "Schlüssel", um zu funktionieren.

1. **Google Gemini API Key:**
    * Gehen Sie zu [Google AI Studio](https://aistudio.google.com/app/apikey).
    * Melden Sie sich mit Ihrem Google-Konto an.
    * Klicken Sie auf **"Create API Key"** und kopieren Sie den angezeigten Schlüssel. Er sieht etwa so aus: `AIzaSy...`.
2. **GitHub Personal Access Token:**
    * Dieser Schlüssel erlaubt dem Agenten, seine Logs in Ihr GitHub-Repository zu schreiben.
    * Gehen Sie zu [GitHub Personal Access Tokens](https://github.com/settings/tokens).
    * Klicken Sie auf **"Generate new token"**.
    * Geben Sie dem Token einen Namen (z.B. "GeminiUbuntuAgent").
    * Setzen Sie eine Gültigkeitsdauer (z.B. 90 Tage).
    * Wählen Sie unter **"Repository permissions"** den Haken bei `repo` (Full control of private repositories).
    * Klicken Sie unten auf **"Generate token"** und kopieren Sie den Schlüssel. Er sieht etwa so aus: `ghp_...`.

### Schritt 5: Die `.env`-Datei konfigurieren

Diese Datei enthält alle geheimen Informationen. Sie wird nicht auf GitHub hochgeladen.

```bash
# Erstelle eine Kopie der Vorlagedatei
cp .env.example .env
```

Öffnen Sie nun die Datei `.env` mit einem Texteditor (z.B. `nano .env`) und tragen Sie Ihre kopierten Schlüssel und Einstellungen ein.

**Detaillierte `.env` Konfiguration:**

```ini
# ==================================
# GitHub Integration
# ==================================
# Dein GitHub Token, den du in Schritt 4 erstellt hast
GITHUB_TOKEN="ghp_DEIN_GITHUB_TOKEN_HIER"
# Das GitHub-Repository, in dem der Agent seine Arbeit protokollieren soll.
# Format: "DEIN_BENUTZERNAME/DEIN_REPO_NAME"
# Beispiel: "philibertschlutzki/gemini-agent-logs"
# WICHTIG: Erstelle dieses Repository zuerst auf GitHub!
GITHUB_REPO="DEIN_BENUTZERNAME/DEIN_LOG_REPO"
# Der Branch, in den geschrieben wird. "main" ist meistens richtig.
GITHUB_BRANCH="main"

# ==================================
# Google Gemini API
# ==================================
# Dein Google API Schlüssel aus Schritt 4
GEMINI_API_KEY="AIzaSy_DEIN_GEMINI_SCHLÜSSEL_HIER"
# Das KI-Modell. "gemini-1.5-flash-latest" ist eine gute Wahl.
GEMINI_MODEL="gemini-1.5-flash-latest"
# Sicherheitslimit: Der Agent stoppt, wenn er mehr als diesen Betrag (in USD) kosten würde.
GEMINI_COST_LIMIT_USD=5.0

# ==================================
# System-Einstellungen
# ==================================
# Der Benutzer, unter dem Befehle ausgeführt werden. "ubuntu" ist bei vielen Cloud-Servern Standard.
SYSTEM_USER="ubuntu"
# Erlaube dem Agenten die Nutzung von sudo. Setze dies auf "false", wenn du ihn stark einschränken willst.
SUDO_ENABLED=true
# Erlaube dem Agenten die Nutzung von root.
ROOT_ENABLED=true
```


***

## 📖 Wie man den Agenten benutzt: Ziele (Objectives) schreiben

Der Agent wird durch Markdown-Dateien gesteuert. Im Verzeichnis `objectives/` finden Sie eine `template.md`. Kopieren Sie diese, um Ihr erstes eigenes Ziel zu erstellen.

```bash
# Wechsle in das objectives-Verzeichnis
cd objectives/

# Kopiere die Vorlage, um ein neues Ziel zu erstellen
cp template.md mein-erstes-ziel.md
```

Öffnen Sie `mein-erstes-ziel.md` und passen Sie es an. Hier ist eine detaillierte Erklärung der einzelnen Abschnitte:

```markdown
# Objective: System aktualisieren und "htop" installieren

## Primary Goal
Das primäre Ziel ist, das System vollständig zu aktualisieren und das Tool "htop" zu installieren.

## Success Criteria
- Das System meldet nach einem "apt upgrade", dass keine weiteren Pakete zum Aktualisieren vorhanden sind.
- Der Befehl "htop --version" wird erfolgreich ausgeführt und gibt eine Versionsnummer zurück.
- Der Befehl "which htop" gibt einen Pfad zurück (z.B. /usr/bin/htop).

## Configuration
# Maximale Anzahl von Zyklen (Planen, Ausführen, Bewerten), bevor der Agent aufgibt.
max_iterations: 5
# Zeitlimit für einen einzelnen Befehl in Sekunden.
command_timeout: 600
# Wie detailliert die Logs sein sollen (DEBUG, INFO, ERROR).
log_level: "INFO"

## Dependencies
# Liste von anderen Objective-Dateinamen (ohne .md), die vorher abgeschlossen sein müssen.
# Lass die Liste leer, wenn es keine Abhängigkeiten gibt.
depends_on: []

## Tags
# Schlagwörter zur Organisation
tags: ["system", "update", "package"]

```


***

## 🏃 Den Agenten starten

Sie haben zwei Möglichkeiten, den Agenten zu starten:

1. **Ein einzelnes Ziel ausführen:**
Führen Sie den Agenten mit dem Pfad zu Ihrer Zieldatei aus.

```bash
# Stelle sicher, dass du im Hauptverzeichnis "gemini_ubuntu_cli" bist
# und deine virtuelle Umgebung "(venv)" aktiv ist.
python -m src.cli.main objectives/mein-erstes-ziel.md
```

2. **Alle Ziele nacheinander ausführen (`run-all`):**
Der Agent arbeitet alle `.md`-Dateien im `objectives/`-Verzeichnis ab und berücksichtigt dabei die `depends_on`-Abhängigkeiten.

```bash
python -m src.cli.main run-all
```


Der Agent beginnt nun mit seiner Arbeit. Sie sehen die ersten Log-Ausgaben im Terminal.

***

## 📊 Den Fortschritt verfolgen: Ihr GitHub Dashboard

Der wahre Fortschritt wird in dem GitHub-Repository sichtbar, das Sie in der `.env`-Datei konfiguriert haben. Alle 10 Minuten pusht der Agent seine Updates dorthin.

**Was Sie in Ihrem Log-Repository finden:**

* **`dashboard.md`**: Eine automatisch generierte Übersichtsseite, die den Status aller Ziele anzeigt.
* **`runs/`**: Ein Ordner für jeden Lauf des Agenten.
    * **`status.md`**: Ein detailliertes Live-Protokoll des aktuellen Ziels. Hier sehen Sie, was der Agent gerade tut und wie er seine Erfolgskriterien bewertet.
    * **`error.log`**: Falls Fehler auftreten, werden sie hier detailliert protokolliert.
* **`learnings/`**: Hier speichert der Agent, welche Lösungsansätze erfolgreich waren, um bei zukünftigen Zielen besser zu werden.
* **`audit.log`**: Eine Sicherheitsspur aller Commits.

Ein Beispiel für das `dashboard.md` könnte so aussehen:

```markdown
# Execution Dashboard

## Current Status
- **Last Update:** 2025-12-11 19:30 UTC
- **Active Objectives:** 1
- **Success Rate:** 100%

## Running Objectives

### 1. mein-erstes-ziel (Iteration 2/5)
- Status: RUNNING
- Progress: 40%
- Next Action: Install package 'htop' using apt.
- ETA: 5 minutes remaining
- [View Details](runs/run_001_2025-12-11_19-25/status.md)
```


***

## 🔐 !! WICHTIGER SICHERHEITSHINWEIS !!

Dieses Tool ist **kein Spielzeug**. Es agiert autonom mit den höchsten Systemprivilegien.

* **Vollständiger Root-Zugriff:** Der Agent kann jeden Befehl ausführen, jede Datei löschen und das System neu starten. Es gibt keine Whitelists oder Sicherheitsabfragen.
* **Autonome Entscheidungen:** Der Agent trifft basierend auf den Anweisungen der KI eigene Entscheidungen.
* **Nur in isolierten Umgebungen verwenden:** Betreiben Sie dieses Tool niemals auf einem kritischen Produktionssystem oder einem Computer mit wichtigen persönlichen Daten. Nutzen Sie es auf einem dedizierten Server oder einer virtuellen Maschine, die Sie notfalls löschen können.

**Der Autor und die Entwickler dieses Tools übernehmen keine Haftung für Schäden, die durch unsachgemäße Nutzung entstehen.**

