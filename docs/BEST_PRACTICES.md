# Best Practices für Gemini Ubuntu CLI

Diese Datei enthält bewiesene Strategien und Empfehlungen für erfolgreiche Nutzung.

## Inhaltsverzeichnis

1. [Objective-Design](#objective-design)
2. [Sicherheit](#sicherheit)
3. [Performance](#performance)
4. [Kosten-Management](#kosten-management)
5. [Monitoring & Logging](#monitoring--logging)
6. [Teamarbeit](#teamarbeit)

---

## Objective-Design

### Strategie 1: Atomare Objectives

**Prinzip:** Ein Objective = Eine klar definierte Aufgabe

```markdown
# ❌ FALSCH: Zu groß
# Objective: System vollständig konfigurieren

## Primary Goal
Installiere alle notwendigen Tools, konfiguriere SSH, setup Firewall,
installiere Docker, konfiguriere Monitoring. Etc.

---

# ✅ RICHTIG: Atomar
# Objective: SSH-Sicherheit verschärfen

## Primary Goal
Deaktiviere Passwort-basierte SSH-Authentifizierung und nutze nur SSH-Keys.
```

**Vorteile:**
- Besseres Debugging (weniger Variablen)
- Schnellere Iterationen
- Leichtere Wiederverwendung
- Bessere Dependencies

### Strategie 2: Klare Erfolgskriterien

```markdown
# ❌ VAGUE
## Success Criteria
- System ist schneller
- Sicherheit ist besser
- Alles funktioniert gut

---

# ✅ KONKRET
## Success Criteria
- Boot-Zeit: < 30 Sekunden (gemessen mit 'systemd-analyze')
- SSH nur auf Port 2222 (keine Passwort-Auth)
- Firewall lasse nur Ports 22, 80, 443 zu (ufw status zeigt nur diese)
- Nginx ist installiert und läuft (systemctl status nginx zeigt "active")
```

**Tipps:**
- Verwende shell-Befehle für Verifikation
- Sei messbar und prüfbar
- Nutze konkrete Zahlen

### Strategie 3: Dependencies nutzen

```markdown
# Objective: Nginx SSL konfigurieren

## Dependencies
depends_on:
  - install-nginx              # Nginx muss erst installiert sein
  - install-certbot           # Certificates brauchen certbot
  - enable-firewall           # Firewall sollte Ports erlauben

# Dies stellt sicher, dass diese Ziele VOR deinem Ziel erfüllt werden
```

**Best Practices:**
- Nutze Dependencies für logische Sequenzen
- Nicht zirkulär (A -> B -> A ist falsch)
- Dokumentiere, warum Abhängigkeiten nötig sind

### Strategie 4: Fehlertoleranz einbauen

```markdown
# Objective: Update System

## Primary Goal
Aktualisiere das System sicher.

## Success Criteria
# Diese sind tolerant gegenüber Fehlern:
- apt update kann ausgeführt werden (auch wenn einzelne Sources fehlschlagen)
- apt upgrade wird erfolgreich durchgeführt
- Keine essentiellen Pakete sind kaputt: dpkg --configure -a zeigt keine Fehler
- Mindestens 2 GB freier Speicherplatz nach Update

## Configuration
max_iterations: 5  # Mehrere Versuche erlauben
command_timeout: 1200  # apt ist slow, viel Zeit geben
```

---

## Sicherheit

### Regel 1: Nie Secrets in Objectives

```markdown
# ❌ FALSCH: Passwort in Objective
## Primary Goal
Nutze Passwort "MySecurePass123!" für SSH.

---

# ✅ RICHTIG: Environment-Variables
## Primary Goal
Nutze SSH-Key aus Environment variable $SSH_PRIVKEY_B64.
```

**Sichere Methoden:**
- Environment-Variablen
- GitHub Secrets (für GitHub Actions)
- Encrypted .env (nicht im Repo)
- Vault-Systeme (Hashicorp Vault, etc.)

### Regel 2: Minimale Priviläge

```ini
# ❌ Zu permissiv
ROOT_ENABLED=true
SUDO_ENABLED=true

---

# ✅ Minimal
ROOT_ENABLED=false
SUDO_ENABLED=true

# Noch besser: Sudo auf bestimmte Befehle beschränken
```

In `/etc/sudoers` (mit `sudo visudo`):
```bash
agent-runner ALL=(ALL) NOPASSWD: /usr/bin/apt, /usr/bin/systemctl
# Agent kann NUR apt und systemctl ohne Passwort nutzen
```

### Regel 3: Audit Logs überprüfen

```bash
# Im GitHub Log-Repository:
cat audit.log

# Du solltest sehen:
# - Was wurde ausgeführt
# - Von wem (Git-User)
# - Wann (Timestamp)
# - Was war das Ergebnis
```

### Regel 4: Backups vor Zustandsnderungen

```bash
# Vor großen Änderungen: Snapshot erstellen
cp -r /etc /etc.backup.2025-12-11

# Oder im Objective:
## Primary Goal
Erstelle Backup von /etc bevor Konfiguration geändert wird.
```

---

## Performance

### Tipp 1: Teste zuerst in isolation

```bash
# Erstelle einfaches Test-Objective
cat > objectives/test-internet.md << 'EOF'
# Objective: Internet-Verbindung testen

## Primary Goal
Teste, dass Internet funktioniert.

## Success Criteria
- ping google.com gibt Responses zurück

## Configuration
max_iterations: 2
command_timeout: 30
log_level: "DEBUG"
EOF

# Starte und beobachte
python -m src.cli.main objectives/test-internet.md
```

### Tipp 2: Nutze die richtige Iteration-Anzahl

| Objective-Typ | max_iterations | Begründung |
| --- | --- | --- |
| Einfache Installation (apt install X) | 2-3 | Meist beim 1. Versuch erfolgreich |
| Paket-Updates | 3-5 | Manchmal braucht es mehrere Versuche |
| Konfiguration-Änderungen | 4-6 | Agent muss iterativ optimieren |
| Komplexe Multi-Schritt-Aufgaben | 7-10 | Viele Fehlerquellen, mehrere Versuche |
| Debugging bestehender Probleme | 10-15 | Agent muss probieren und lernen |

### Tipp 3: Befehle-Timeouts klug wählen

```yaml
# Für schnelle Befehle
command_timeout: 30  # ping, echo, ls, etc.

# Für normale Befehle
command_timeout: 120  # apt install, systemctl, etc.

# Für lange Befehle
command_timeout: 600  # apt update (kann 2+ Minuten dauern)

# Für sehr lange Befehle
command_timeout: 1200  # Docker builds, kompilierungen
```

### Tipp 4: Caching nutzen (falls implementiert)

```bash
# Wenn zwei Objectives denselben Befehl ausführen,
# kann der Agent den Ergebnis cachen:

# Objective 1: apt update
# Objective 2: apt install htop
# Objective 3: apt install vim

# Wenn apt update gecacht wird, sparen Sie Zeit und Kosten!
```

---

## Kosten-Management

### Strategie: Cost-Aware Objectives

**Kostenmodell (Dezember 2025):**
- Input: ~$0.075 pro Million Tokens
- Output: ~$0.30 pro Million Tokens
- 1 Token ≈ 4 Zeichen
- Typical Request: 50-200k Tokens
- **Kosten pro Request: ~$0.002 - $0.010 USD**

### Taktik 1: Token reduzieren

```ini
# Sparsam (schnelle Tests)
GEMINI_MAX_TOKENS_PER_REQUEST=30000  # ~$0.002/request

# Ausgewogen (normal)
GEMINI_MAX_TOKENS_PER_REQUEST=100000  # ~$0.007/request

# Ausführl  (komplexe Aufgaben)
GEMINI_MAX_TOKENS_PER_REQUEST=200000  # ~$0.015/request
```

### Taktik 2: Kostenbudget setzen

```ini
# Harte Grenze: Agent stoppt wenn überschritten
GEMINI_COST_LIMIT_USD=5.0

# Beispiel-Budget:
# Tests:        $1.00
# Entwicklung:  $5.00
# Produktion:   $20.00
```

### Taktik 3: Batch-Processing

```bash
# Statt 10 separate Runs:
for i in {1..10}; do
  python -m src.cli.main objectives/batch_$i.md
done

# Besser: Ein Objective mit Dependencies
# (reuse Kontext, spart Kosten)
```

---

## Monitoring & Logging

### Dashboard analysieren

**Jeden Lauf:**
```bash
# 1. Öffne dein GitHub Log-Repository
https://github.com/YOUR_USERNAME/gemini-agent-logs

# 2. Schaue dir dashboard.md an:
# - Status der Objectives
# - Erfolgsrate
# - Fehler

# 3. Klick auf Run-Details:
# - Welche Befehle wurden ausgeführt?
# - Welche Fehler traten auf?
# - Wie lange dauerte jede Iteration?
```

### Error-Muster erkennen

```bash
# In error.log:
grep "Package not found" error.log
grep "timeout" error.log
grep "Permission denied" error.log

# Dies zeigt systemische Probleme
# die du in künftige Objectives einbauen kannst
```

---

## Teamarbeit

### Multi-User Setup

```bash
# Mehrere User, eine Installation:
sudo adduser agent-dev1
sudo adduser agent-dev2

# Jeder hat eigene .env:
cp .env .env.agent-dev1
cp .env .env.agent-dev2

# Jeder startet mit seiner .env:
env $(cat .env.agent-dev1 | xargs) python -m src.cli.main objectives/dev1-goals.md
```

### Versionskontrolle

```bash
# Objectives in Git versionieren:
git add objectives/
git commit -m "objectives: add new security goals"
git push

# Damit andere Deinen Progress sehen
```

### Code Review für Objectives

```markdown
# Bevor ein großes Objective ausgeführt wird,
# lass es von jemandem reviewen:

# Review-Checklist:
- [ ] Primary Goal ist klar und konkret
- [ ] Success Criteria sind messbar
- [ ] Dependencies sind korrekt
- [ ] Keine Secrets in der Datei
- [ ] max_iterations ist angemessen
- [ ] command_timeout ist angemessen
```

---

## Real-World Examples

### Beispiel 1: Web-Server Setup

```markdown
# Objective 1: update-system
depends_on: []

# Objective 2: install-nginx
depends_on: [update-system]

# Objective 3: configure-nginx
depends_on: [install-nginx]

# Objective 4: install-ssl
depends_on: [install-nginx]

# Objective 5: optimize-performance
depends_on: [install-nginx]
```

Diese Sequenz stellt sicher, dass Objectives in korrekter Reihenfolge ausgeführt werden.

### Beispiel 2: Security Hardening

```markdown
# Objective: ssh-security
## Success Criteria
- PermitRootLogin=no in /etc/ssh/sshd_config
- PasswordAuthentication=no
- SSH lauscht auf Port 2222
- SSH-Service ist erreichbar

max_iterations: 5
command_timeout: 120
```

### Beispiel 3: Application Deployment

```markdown
# Objective: deploy-app
## Primary Goal
Deployiere die Anwendung und stelle sicher, dass sie läuft.

## Success Criteria
- Git Repository ist geklont
- Dependencies sind installiert (pip install -r requirements.txt erfolgreich)
- Anwendung läuft auf Port 8000 (curl localhost:8000 gibt HTTP 200 zurück)
- Anwendung ist als systemd-Service konfiguriert

max_iterations: 8
command_timeout: 600
```

---

## Troubleshooting-Guide für Best Practices

### "Agent macht immer wieder dasselbe - wird nicht schlauer"

**Grund:** Keine "learning"-Mechanik implementiert.

**Lösung:** Nutze `learnings/` Ordner in GitHub:
1. Nach erfolgreichem Run: Dokumentiere, was funktioniert hat
2. Künftige Objectives können diese Patterns nutzen
3. Beispiel: `learnings/successful_patterns.md`

### "Objectives failn random manchmal"

**Grund:** Zu hohe Komplexität, nicht-atomare Ziele.

**Lösung:** 
1. Splitte in kleinere Objectives
2. Erhöhe max_iterations
3. Erhöhe command_timeout

---

**Letzte Aktualisierung:** Dezember 2025
