# 🤖 Über Gemini Ubuntu CLI

## Was ist das?

**Gemini Ubuntu CLI** ist ein autonomer **KI-Systemadministrator** für Ubuntu Linux. Es nutzt die **Google Gemini 2.5 Flash API**, um komplexe Systemaufgaben vollständig selbstständig zu bewältigen.

Statt einzelne Linux-Befehle auszugeben, beschreiben Sie einfach, was Sie erreichen möchten. Der KI-Agent:
- 📋 Analysiert den aktuellen Systemzustand
- 🧠 Erstellt einen intelligenten Aktionsplan
- ⚡ Führt Befehle autonom aus
- ✅ Überprüft den Erfolg
- 🔄 Iteriert, bis das Ziel erreicht ist
- 📊 Protokolliert alles in GitHub

## 🎯 Anwendungsfälle

- **System-Wartung:** Automatische Updates, Patches, Cleanup
- **Server-Setup:** Nginx, Docker, PostgreSQL, etc. Installation & Konfiguration
- **Security Hardening:** SSH-Sicherheit, Firewall-Regeln, SSL-Zertifikate
- **Monitoring:** Log-Aggregation, Metriken, Alerts einrichten
- **Batch-Operations:** 100+ ähnliche Systeme gleichzeitig aktualisieren
- **Disaster Recovery:** Automatische Systemwiederherstellung

## 🚀 Schnellstart

```bash
# 1. Klone das Repository
git clone https://github.com/philibertschlutzki/gemini_ubuntu_cli.git
cd gemini_ubuntu_cli

# 2. Umgebung einrichten
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 3. Konfiguriere .env (mit Gemini API Key & GitHub Token)
cp .env.example .env
nano .env

# 4. Schreibe dein erstes Ziel
cat > objectives/hello.md << 'EOF'
# Objective: System aktualisieren

## Primary Goal
Aktualisiere das System und installiere htop.

## Success Criteria
- apt upgrade zeigt keine Fehler
- htop ist installiert und funktioniert
EOF

# 5. Starte den Agenten
python -m src.cli.main objectives/hello.md
```

## 📊 Features

| Feature | Beschreibung |
| --- | --- |
| 🤖 **Autonome KI** | Nutzt Google Gemini für intelligente Entscheidungen |
| 📝 **Markdown-Ziele** | Definiere Ziele einfach in Markdown (keine Code-Kenntnisse nötig) |
| 📈 **Live-Monitoring** | Echtzeitüberwachung via GitHub Dashboard |
| 🧠 **Lernfähig** | Agent speichert erfolgreiche Patterns für zukünftige Aufgaben |
| 🔗 **Abhängigkeiten** | Objective können voneinander abhängen (Reihenfolge automatisch) |
| 💰 **Kostenoptimiert** | Nutzung von Gemini 2.5 Flash ist extrem günstig (<$1/Monat normal) |
| 📊 **Audit-Trail** | Jede Aktion wird protokolliert und zu GitHub gepusht |
| 🔐 **Sicher** | Isolierte Umgebung, vollständige Audit Logs, API-Keys in .env |

## 📚 Dokumentation

- **[README](README.md)** — Vollständige Anleitung für Anfänger
- **[Advanced Configuration](docs/ADVANCED_CONFIGURATION.md)** — Fortgeschrittene Konfiguration
- **[Troubleshooting](docs/TROUBLESHOOTING.md)** — Fehlerbehandlung & Debugging
- **[Best Practices](docs/BEST_PRACTICES.md)** — Best Practices & Strategien
- **[API Reference](docs/API_REFERENCE.md)** — Technische API-Dokumentation

## 🏗️ Architektur

```
CLI Interface (objectives/*.md)
        ↓
   Agent Loop
        ├→ Evaluate (Systemzustand)
        ├→ Plan (KI generiert Aktionsplan)
        ├→ Execute (Befehle mit root/sudo)
        ├→ Assess (Erfolgskriterien prüfen)
        └→ [Wiederholen bis Ziel erreicht]
        ↓
GitHub Integration (Logging & Dashboard)
```

## 🔧 Systemanforderungen

- **OS:** Ubuntu 20.04 LTS oder neuer
- **Python:** 3.10+
- **Speicher:** Min. 40 GB frei
- **Root/Sudo:** Vollständiger Zugriff erforderlich
- **APIs:** Google Gemini API Key, GitHub Personal Access Token
- **Internet:** Stabile Verbindung erforderlich

## ⚠️ Sicherheit

**WICHTIG:** Dieses Tool agiert mit **vollständigen Root-Privilegien**. Es kann:
- Beliebige Befehle ausführen
- Dateien löschen
- Systemeinstellungen ändern

**Nutze es nur in:**
- Isolierten Umgebungen (VMs, dedizierten Servern)
- Nicht auf Produktionssystemen mit kritischen Daten
- Mit vollständigen Backups
- Nach gründlicher Überprüfung jedes Objectives

## 📈 Erfolgsraten

In Tests erreicht der Agent:
- **Einfache Aufgaben:** 95%+ Erfolgsrate
- **Mittlere Aufgaben:** 80%+ Erfolgsrate
- **Komplexe Aufgaben:** 60-70% Erfolgsrate

Die meisten Fehlschläge sind lösbar durch bessere Objective-Formulierung.

## 💡 Beispiel-Objectives

### Beispiel 1: Webserver-Setup
```markdown
# Objective: Nginx + SSL konfigurieren

## Primary Goal
Installiere Nginx, konfiguriere SSL mit Let's Encrypt.

## Success Criteria
- Nginx ist installiert (nginx -v funktioniert)
- SSL-Zertifikat existiert (/etc/letsencrypt/live/...)
- Nginx lauscht auf Port 443
- curl https://localhost gibt HTTP 200 zurück

## Configuration
max_iterations: 5
command_timeout: 600
```

### Beispiel 2: System-Hardening
```markdown
# Objective: SSH Security Hardening

## Primary Goal
Härtung der SSH-Konfiguration für maximale Sicherheit.

## Success Criteria
- PermitRootLogin=no in /etc/ssh/sshd_config
- PasswordAuthentication=no
- SSH lauscht auf Port 2222
- Key-basierte Auth ist funktionsfähig

## Configuration
max_iterations: 4
command_timeout: 120
```

## 🤝 Beitrag

Beiträge sind willkommen! Folgende Bereiche brauchen Help:
- Tests & Verbesserungen
- Neue Executor-Typen (Docker, Kubernetes, etc.)
- Integration mit anderen Services (Slack, Datadog, etc.)
- Dokumentation & Beispiele
- Bug-Reports & Feature-Requests

## 📄 Lizenz

MIT License - Siehe [LICENSE](LICENSE) für Details.

## 💬 Support

- **GitHub Issues:** [Hier](https://github.com/philibertschlutzki/gemini_ubuntu_cli/issues)
- **Dokumentation:** Siehe Links oben
- **Debugging:** Siehe [Troubleshooting Guide](docs/TROUBLESHOOTING.md)

---

## 🎓 Wie es funktioniert (Vereinfacht)

```
Du schreibst:                          Agent macht:
┌─────────────────────────────┐       ┌──────────────────────────────┐
│ Objective:                  │   →   │ 1. Prüft: Ist htop da? NEIN  │
│ "Installiere htop"          │       │ 2. Plant: apt install htop   │
│                             │       │ 3. Führt aus: ✓ Erfolg       │
│ Success Criteria:           │       │ 4. Prüft: htop funktioniert? │
│ - htop funktioniert         │       │    JA → Ziel erreicht! ✓     │
└─────────────────────────────┘       └──────────────────────────────┘
```

Das Ganze wiederholt sich automatisch bis zum Erfolg (max. 5x).

---

**🚀 Bereit anzufangen?** → [Zur Anleitung](README.md)

**Letzte Aktualisierung:** Dezember 2025
