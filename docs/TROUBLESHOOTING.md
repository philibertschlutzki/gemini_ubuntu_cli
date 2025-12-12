# Fehlerbehebung & Debugging

Diese Datei hilft dir, die häufigsten Probleme zu lösen.

## Inhaltsverzeichnis

1. [Installation-Fehler](#installation-fehler)
2. [Konfiguration-Fehler](#konfiguration-fehler)
3. [Laufzeit-Fehler](#laufzeit-fehler)
4. [GitHub Integration Probleme](#github-integration-probleme)
5. [Performance-Probleme](#performance-probleme)
6. [System-spezifische Fehler](#system-spezifische-fehler)
7. [Debugging-Techniken](#debugging-techniken)

---

## Installation-Fehler

### Fehler: "python3: command not found"

**Ursache:** Python ist nicht installiert.

**Lösung:**
```bash
# Ubuntu/Debian
sudo apt update
sudo apt install python3 python3-venv python3-pip

# Überprüfe Installation
python3 --version
```

### Fehler: "No module named 'venv'"

**Ursache:** venv-Modul nicht vorhanden.

**Lösung:**
```bash
# Ubuntu
sudo apt install python3-venv

# Virtual Environment neu erstellen
rm -rf venv/
python3 -m venv venv
source venv/bin/activate
```

### Fehler: "Permission denied" beim Aktivieren von venv

**Ursache:** Berechtigungsproblem beim Aktivierungsskript.

**Lösung:**
```bash
# Berechtigungen ändern
chmod +x venv/bin/activate

# Neu aktivieren
source venv/bin/activate

# Alternativ (keine Berechtigung nötig):
bash venv/bin/activate
```

### Fehler: "pip: command not found"

**Ursache:** pip nicht installiert oder venv nicht aktiv.

**Lösung:**
```bash
# Überprüfe, dass venv aktiv ist
echo $VIRTUAL_ENV  # Sollte einen Pfad anzeigen

# Falls leer, aktivieren:
source venv/bin/activate

# pip aktualisieren
python -m pip install --upgrade pip

# requirements neu installieren
pip install -r requirements.txt
```

### Fehler: "ERROR: Could not find a version that satisfies the requirement"

**Ursache:** Paket-Kompatibilitätsproblem (z.B. falsches Python-Version).

**Lösung:**
```bash
# Überprüfe Python-Version
python3 --version  # Sollte 3.10+ sein

# Falls zu alt, aktualisieren oder ein neueres Python nutzen:
python3.11 -m venv venv
source venv/bin/activate

# Cache löschen und neu installieren
pip install --upgrade pip setuptools wheel
pip install -r requirements.txt --no-cache-dir
```

---

## Konfiguration-Fehler

### Fehler: "FileNotFoundError: .env file not found"

**Ursache:** .env-Datei existiert nicht.

**Lösung:**
```bash
# Überprüfe, dass du im richtigen Verzeichnis bist
pwd  # Sollte .../gemini_ubuntu_cli enden

# Erstelle .env aus Template
cp .env.example .env

# Bearbeite .env mit deinen Daten
nano .env
```

### Fehler: "KeyError: 'GITHUB_TOKEN'"

**Ursache:** Umgebungsvariable nicht in .env gesetzt.

**Lösung:**
```bash
# Überprüfe .env
cat .env | grep GITHUB_TOKEN

# Falls leer oder nicht vorhanden:
nano .env

# Stelle sicher, dass die Zeile so aussieht:
GITHUB_TOKEN=ghp_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx

# Speichern (Ctrl+X, Y, Enter in nano)
```

### Fehler: "invalid GITHUB_REPO format"

**Ursache:** GITHUB_REPO hat falsches Format.

**Lösung:**
```bash
# Format sollte sein: username/repo-name
# RICHTIG:   GITHUB_REPO=philibertschlutzki/gemini-agent-logs
# FALSCH:    GITHUB_REPO=https://github.com/philibertschlutzki/gemini-agent-logs
# FALSCH:    GITHUB_REPO=gemini-agent-logs

# Korrigiere in .env und starte neu
```

### Fehler: "GEMINI_API_KEY is invalid"

**Ursache:** API-Key ist abgelaufen oder ungueltig.

**Lösung:**
```bash
# Erstelle einen neuen Key
# 1. Gehe zu https://aistudio.google.com/app/apikey
# 2. Klick "Create new secret key"
# 3. Kopiere den neuen Key
# 4. Aktualisiere .env

nano .env
# Setze GEMINI_API_KEY=AIzaSy_NEUER_KEY_HIER

# Teste
python -c "import google.generativeai as genai; genai.configure(api_key='$GEMINI_API_KEY'); print('OK')"
```

---

## Laufzeit-Fehler

### Fehler: "ModuleNotFoundError: No module named 'google'"

**Ursache:** Abhängigkeiten nicht installiert oder venv nicht aktiv.

**Lösung:**
```bash
# Aktiviere venv
source venv/bin/activate

# Installiere packages
pip install -r requirements.txt

# Teste
python -c "import google.generativeai; print('OK')"

# Falls immer noch nicht funktioniert:
pip install google-generativeai --upgrade
```

### Fehler: "Objective file not found"

**Ursache:** Objective-Datei existiert nicht.

**Lösung:**
```bash
# Überprüfe Dateiname
ls -la objectives/

# Stelle sicher, dass die Datei existiert und eine .md-Endung hat
# Korrekt: objectives/mein-ziel.md
# Falsch:  objectives/mein-ziel (ohne .md)

# Starten mit richtiger Datei
python -m src.cli.main objectives/mein-ziel.md
```

### Fehler: "Invalid YAML in objective file"

**Ursache:** YAML-Syntax-Fehler in der Configuration-Sektion.

**Lösung:**
```bash
# Überprüfe Einrückung in Configuration
# YAML braucht konsistente Einrükung (2 Leerzeichen)

# RICHTIG:
## Configuration
max_iterations: 5
command_timeout: 600

# FALSCH (inconsistent eingeindent):
## Configuration
 max_iterations: 5
  command_timeout: 600

# Online-Validator: https://www.yamllint.com/
```

### Fehler: "sudo: command not found"

**Ursache:** sudo ist nicht installiert (unwahrscheinlich) oder Zugriff limitiert.

**Lösung:**
```bash
# Überprüfe sudo
which sudo

# Überprüfe Zugriff
sudo -l

# Falls kein Zugriff, als root starten
sudo python -m src.cli.main objectives/test.md
```

### Fehler: "Command 'apt' not found"

**Ursache:** Nicht auf Ubuntu/Debian.

**Lösung:**
```bash
# Überprüfe OS
lsb_release -a
uname -a

# Dieses Tool funktioniert nur auf Ubuntu/Debian
# Für andere Linux-Distros: Befehle anpassen
  # RHEL/CentOS: apt → dnf/yum
  # Alpine: apt → apk
```

---

## GitHub Integration Probleme

### Fehler: "401 Unauthorized" bei GitHub

**Ursache:** GitHub Token ungueltig oder abgelaufen.

**Lösung:**
```bash
# Teste aktuellen Token
curl -H "Authorization: token ghp_DEIN_TOKEN" \
  https://api.github.com/user

# Falls Fehler: Neuen Token erstellen
# 1. https://github.com/settings/tokens
# 2. Lösche alten Token
# 3. "Generate new token"
# 4. Kopiere und aktualisiere .env

# Test
cat .env | grep GITHUB_TOKEN
```

### Fehler: "Repository not found"

**Ursache:** GITHUB_REPO existiert nicht oder ist nicht erreichbar.

**Lösung:**
```bash
# Überprüfe GITHUB_REPO-Format
cat .env | grep GITHUB_REPO
# Sollte aussehen wie: username/repo-name

# Stelle sicher, dass das Repository existiert:
# https://github.com/YOUR_USERNAME/YOUR_REPO

# Falls nicht, erstelle es:
# 1. https://github.com/new
# 2. Gib Namen ein
# 3. Click "Create repository"
```

### Fehler: "Push failed: permission denied"

**Ursache:** GitHub Token hat nicht genügend Berechtigungen.

**Lösung:**
```bash
# Erstelle neuen Token mit vollem Repo-Zugriff:
# 1. https://github.com/settings/tokens
# 2. "Generate new token"
# 3. Überprüfe: repository permissions -> repo (Full control)
# 4. Aktualisiere .env und teste wieder
```

### Logs werden nicht zu GitHub gepusht

**Ursache:** Netzwerkproblem oder Timing-Problem.

**Lösung:**
```bash
# Reduziere COMMIT-Interval für Testing
AUTO_COMMIT_INTERVAL_MINUTES=1

# Starte Agent neu und beobachte
python -m src.cli.main objectives/test.md

# Überprüfe manuell
cd /tmp/gemini-logs  # Temporares Repo
git log --oneline | head -5

# Falls immer noch nicht funktioniert: DEBUG-Mode aktivieren
LOG_LEVEL=DEBUG python -m src.cli.main objectives/test.md
```

---

## Performance-Probleme

### Agent ist sehr langsam

**Lösungen (in dieser Reihenfolge):**

1. **Reduziere Modell-Komplexität:**
   ```ini
   GEMINI_MODEL=gemini-2.5-flash  # Schneller
   GEMINI_MAX_TOKENS_PER_REQUEST=50000  # Reduziert
   ```

2. **Reduziere Objective-Komplexität:**
   ```yaml
   max_iterations: 2    # Statt 5
   command_timeout: 300  # Statt 600
   ```

3. **Nutze schnellere Befehle:**
   ```bash
   # Langsam: apt list --upgradable (dauert lange)
   # Schnell: which htop (schnell)
   ```

### API-Aufrufe sind zu langsam

**Lösung:**
```bash
# Nutze schnelleres Modell
GEMINI_MODEL=gemini-2.5-flash

# Reduziere Token
GEMINI_MAX_TOKENS_PER_REQUEST=30000

# Nutze Caching (falls implementiert)
GEMINI_ENABLE_CACHING=true
```

### Zu hohe Kosten

**Lösung:**
```bash
# Begrenzte Kosten
GEMINI_COST_LIMIT_USD=5.0  # Agent stoppt wenn überschritten

# Günstiges Modell
GEMINI_MODEL=gemini-2.5-flash

# Reduziere Token
GEMINI_MAX_TOKENS_PER_REQUEST=30000

# Weniger Iterationen
max_iterations: 2

# Überwache
cat runs/*/cost.log
```

---

## System-spezifische Fehler

### Fehler: "Command timed out" bei apt

**Ursache:** apt braucht länger als command_timeout.

**Lösung:**
```yaml
# In deinem Objective:
command_timeout: 1200  # 20 Minuten statt 10

# Oder mit apt-Optionen beschleunigen:
# apt -y --no-install-recommends install package
```

### Fehler: "Disk space full"

**Ursache:** Kein Speicherplatz mehr.

**Lösung:**
```bash
# Überprüfe Speicherplatz
df -h

# Leere Cache
sudo apt clean
sudo apt autoclean

# Lösche alte Logs
rm -rf logs/*
rm -rf runs/*  # WARNUNG: Löscht auch Ausführungs-Logs
```

### Fehler: "Connection refused" zu localhost

**Ursache:** Service läuft nicht auf dem erwarteten Port.

**Lösung:**
```bash
# Überprüfe den Service
sudo systemctl status nginx  # oder welcher Service

# Starte ihn
sudo systemctl start nginx

# Überprüfe Port
sudo netstat -tlnp | grep LISTEN
```

---

## Debugging-Techniken

### 1. Debug-Logs aktivieren

```bash
# In .env
LOG_LEVEL=DEBUG

# Oder direkt
DEBUG=1 python -m src.cli.main objectives/test.md 2>&1 | tee debug.log
```

### 2. Manuell einen Befehl testen

```bash
# Bevor du ein Objective mit diesem Befehl startest, teste ihn:
# Falls Objective sagt:
#   apt update

# Teste manuell:
sudo apt update
echo $?  # 0 = erfolg, non-zero = fehler
```

### 3. Environment-Variablen prüfen

```bash
# Prüfe alle
env | grep GEMINI
env | grep GITHUB
env | grep LOG

# Oder spezifisch
echo $GEMINI_API_KEY
echo $GITHUB_TOKEN
```

### 4. .env-Datei validieren

```bash
# Überprüfe auf Syntax-Fehler
python -c "
from dotenv import load_dotenv
load_dotenv('.env')
import os
for key in ['GITHUB_TOKEN', 'GEMINI_API_KEY', 'GITHUB_REPO']:
    value = os.getenv(key)
    print(f'{key}: {'SET' if value else 'MISSING'}')
"
```

### 5. Git-Status überprüfen (für GitHub-Fehler)

```bash
# Überprüfe lokales Logging-Repo
cd /tmp/gemini-logs
git status
git log --oneline -5

# Manueller Push
git push origin main
```

### 6. API-Verbindung testen

```bash
# Google Gemini API
python -c "
import google.generativeai as genai
genai.configure(api_key='$GEMINI_API_KEY')
response = genai.GenerativeModel('gemini-2.5-flash').generate_content('Hello')
print('Gemini API: OK')
"

# GitHub API
curl -H \"Authorization: token $GITHUB_TOKEN\" \
  https://api.github.com/user/repos
```

---

## Weitere Ressourcen

- **Offizielle Docs:** [Google Gemini API](https://ai.google.dev/)
- **GitHub Docs:** [Personal Access Tokens](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens)
- **Python Docs:** [subprocess](https://docs.python.org/3/library/subprocess.html)

---

**Letzte Aktualisierung:** Dezember 2025

⚠️ Wenn dein Problem hier nicht aufgelistet ist, erstelle einen [GitHub Issue](https://github.com/philibertschlutzki/gemini_ubuntu_cli/issues) mit:
- Vollständige Fehlermeldung
- Befehle, die du ausgeführt hast
- Dein OS und Python-Version
- .env-Datei (ohne geheime Keys!)
