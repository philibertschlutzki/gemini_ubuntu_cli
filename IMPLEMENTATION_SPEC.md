# IMPLEMENTATION SPECIFICATION v2.0
## Gemini Ubuntu CLI - Autonomous Objective Executor

**Version:** 2.0  
**Status:** Approved by Product Owner  
**Last Updated:** December 11, 2025  
**Target Release:** Q1 2025

---

## 📋 EXECUTIVE SUMMARY

Das System wird von einem **Remote-API-basierten Fernverwaltungstool** zu einem **autonomen, lokal-gesteuerten Zielerfüllungssystem** umgewandelt.

**Kernmerkmale:**
- ✅ Markdown-basierte Zielsetzung (GitHub Repository)
- ✅ Autonome Closed-Loop-Ausführung bis Ziel erreicht
- ✅ Vollständiger Sudo/Root-Zugriff (keine Whitelists mehr)
- ✅ 40GB Speicher für Gemini-Kontext & Learnings
- ✅ Gemini-2.5-Flash mit maximales Kontext-Window
- ✅ GitHub Repository für alle Logs, Status, Dashboard
- ✅ Multi-Objective Support mit Abhängigkeits-Management
- ✅ Automatisierte Token-Limit & Cost-Tracking

---

## 🎯 DECISION MATRIX - FINALE ENTSCHEIDUNGEN

### Architektur & Design (9.1)

| Frage | Entscheidung | Implementierung |
|-------|-------------|-----------------|
| **F1: Versionierung** | ✅ **Git-Integration** | Objectives in GitHub Repo, auto-commit nach jeder Iteration |
| **F2: Token-Limit** | ✅ **Einstellbar pro Objective** | `max_tokens: 100000` in objective.md |
| **F3: Gemini-Fehler** | ✅ **Abbruch** | Error ins Log, Status.md aktualisieren, Exit |
| **F4: Parallel-Execution** | ✅ **Ja (unabhängig)** | Queue-System für unabhängige Objectives |
| **F5: Abhängigkeiten** | ✅ **Sequenziell** | `depends_on: [objective_1, objective_2]` |

### Success Criteria & Verifizierung (9.2)

| Frage | Entscheidung | Implementierung |
|-------|-------------|-----------------|
| **F6: Evaluierung** | ✅ **Gemini-basiert** | Gemini evaluiert "Ist Kriterium erfüllt?" |
| **F7: Toleranzwerte** | ✅ **Einstellbar** | `tolerance: "5%"` oder `tolerance: "100ms"` |
| **F8: Timeout** | ✅ **Einstellbar** | `command_timeout: 300` (Sekunden) |
| **F9: Rollback** | ✅ **Nein** | Nur detailliertes Logging im Error-Log |

### Sicherheit & Constraints (9.3)

| Frage | Entscheidung | Implementierung |
|-------|-------------|-----------------|
| **F10: Constraints** | ✅ **Keine** | System hat volle Freiheit |
| **F11: User-Bestätigung** | ✅ **Nein** | Autonome Ausführung, keine Prompts |
| **F12: Whitelist** | ✅ **Keine** | System kann alle Befehle ausführen |
| **F13: Sudo-Zugang** | ✅ **Vollständig** | SSH-Keys, Root, vollständiger Systemzugriff |

### Kontext & Gedächtnis (9.4)

| Frage | Entscheidung | Implementierung |
|-------|-------------|-----------------|
| **F14: Kontext-Window** | ✅ **Maximales (gemini-2.5-flash)** | Mit 40GB Speicher für Persistierung |
| **F15: Fehlerwiederholung** | ✅ **Max 3x, dann Error Log** | `max_retries: 3` |
| **F16: Learnings** | ✅ **Ja (40GB Speicher)** | `learnings/` Verzeichnis im Repo |
| **F17: Prompt-Optimierung** | ✅ **Ja** | Erfolgreiche Patterns in Prompt-Templates |

### User Experience & Reporting (9.5)

| Frage | Entscheidung | Implementierung |
|-------|-------------|-----------------|
| **F18: Konsolausgabe** | ✅ **Alle 10min ins GitHub Repo gepusht** | Auto-commit status.md & logs/ |
| **F19: Benachrichtigungen** | ✅ **Nur GitHub Repo** | Keine Email/Slack |
| **F20: Vor/Nach-Vergleich** | ✅ **Ja im Repo** | `snapshots/before_after.json` |
| **F21: Performance-Metriken** | ✅ **Ja (Dashboard)** | `dashboard.md` im Repo |
| **F22: Pause & Resume** | ✅ **Ja (einstellbar)** | `pause_on_iteration: 5` Parameter |

### Integration & Erweiterbarkeit (9.6)

| Frage | Entscheidung | Implementierung |
|-------|-------------|-----------------|
| **F23: CLI-Interface** | ✅ **Nein, nur Markdown** | `objectives.md` File für Management |
| **F24: Web-UI/Dashboard** | ✅ **GitHub Repo Dashboard** | Auto-generated `dashboard.md` alle 10min |
| **F25: Webhooks** | ✅ **Nein** | Nur GitHub Repo |
| **F26: Export-Formate** | ✅ **Nur Markdown** | Alles im GitHub Repo als .md |

### Fehlerbehandlung (9.7)

| Frage | Entscheidung | Implementierung |
|-------|-------------|-----------------|
| **F27: Unerwartete Ausgaben** | ✅ **Detailliertes Logging** | `error.log` mit vollständigem Context |
| **F28: Timeout-Handling** | ✅ **Gemini entscheiden** | API wartet, System toleriert längere Bedenkzeit |
| **F29: API-Ausfälle** | ✅ **Fehler im Log** | Exit mit Error-Message |
| **F30: Partial Success** | ✅ **Einstellbar pro Objective** | `success_mode: "partial" | "iterate_endless"` |

### Konfiguration & Verwaltung (9.8)

| Frage | Entscheidung | Implementierung |
|-------|-------------|-----------------|
| **F31: Konfiguration** | ✅ **Human-readable Markdown** | Alles in objective.md, nur Keys in .env |
| **F32: Logging-Level** | ✅ **Einstellbar pro Objective** | `log_level: "DEBUG" | "INFO" | "ERROR"` |
| **F33: Rate-Limiting** | ✅ **Nein (Gemini Cost-Limit)** | Gemini entscheidet via Token-Limit |
| **F34: Audit-Trail** | ✅ **Ja im Repo** | `audit.log` mit Git-Commits |

### Spezielle Features (9.9)

| Frage | Entscheidung | Implementierung |
|-------|-------------|-----------------|
| **F35: Dry-Run Mode** | ✅ **Ja mit Validierungslogik** | `validate_only: true` in objective.md |
| **F36: Rollback-Log** | ✅ **Nein** | Nur Dokumentation |
| **F37: Intelligente Planung** | ✅ **Einstellbar pro Objective** | `multiple_solutions: true` Parameter |
| **F38: Token-Tracking** | ✅ **Nein (Gemini Cost-Limit)** | Nur Cost-Limit, kein Tracking |

### Transition Phase (9.10)

| Frage | Entscheidung | Implementierung |
|-------|-------------|-----------------|
| **F39: Rückwärts-Kompatibilität** | ✅ **Nein** | Kompletter Neustart |
| **F40: Migration-Tool** | ✅ **Nein** | Frische Objectives schreiben |
| **F41: Hybrid-Mode** | ✅ **Nein** | Nur neues System |
| **F42: Cleanup** | ✅ **Ja** | Alle Alt-Komponenten entfernen |

---

## 📁 NEUE ARCHITEKTUR

### Dateistruktur

```
gemini_ubuntu_cli_v2/
│
├── src/
│   ├── core/
│   │   ├── objective_parser.py          # Markdown → ObjectiveSpec
│   │   ├── objective_runner.py          # Main Loop (Herz des Systems)
│   │   ├── context_manager.py           # Gemini-Kontext Management (40GB)
│   │   ├── state_assessor.py            # System-State Evaluation
│   │   └── objective_scheduler.py       # Multi-Objective Queue + Dependencies
│   │
│   ├── execution/
│   │   ├── action_executor.py           # Befehl-Ausführung (full sudo/root)
│   │   ├── criteria_evaluator.py        # Gemini-basierte Kriterium-Bewertung
│   │   └── retry_handler.py             # Max 3x Retry-Logik
│   │
│   ├── reporting/
│   │   ├── markdown_reporter.py         # Status.md Live-Updates (10min)
│   │   ├── dashboard_generator.py       # dashboard.md Auto-Gen
│   │   ├── error_logger.py              # error.log Detailliert
│   │   └── github_publisher.py          # Auto-Push zu GitHub (10min)
│   │
│   ├── ai/
│   │   ├── gemini_async.py              # Gemini API (full context window)
│   │   ├── prompt_builder.py            # Prompt mit Learnings
│   │   ├── token_manager.py             # Token-Limit Management
│   │   └── cost_tracker.py              # Cost Reporting
│   │
│   ├── learning/
│   │   ├── learnings_store.py           # 40GB Speicher Management
│   │   ├── pattern_extractor.py         # Erfolgreiche Patterns
│   │   └── prompt_optimizer.py          # Prompt-Optimierung
│   │
│   ├── shared/
│   │   ├── config.py                    # Settings
│   │   ├── models.py                    # Pydantic Models
│   │   ├── logger.py                    # Logging Setup
│   │   └── github_client.py             # GitHub API Integration
│   │
│   └── cli/
│       └── main.py                      # Entry Point
│
├── objectives/                          # User-Objectives
│   ├── README.md                        # Anleitung
│   └── template.md                      # Vorlage
│
├── .github/workflows/                   # GitHub Actions
│   └── runner.yml                       # Auto-trigger für Objectives
│
├── requirements.txt
├── .env.example
└── README.md
```

### Module zum ENTFERNEN

```
❌ src/main.py                    (FastAPI Server)
❌ api/                           (REST-Endpoints)
❌ src/rate_limiter.py           (nicht nötig, lokal)
❌ src/security.py               (kein Whitelist mehr)
```

---

## 📝 OBJECTIVE-FILE FORMAT (Markdown)

### Minimales Beispiel

```markdown
# Objective: nginx Performance Tuning

## Primary Goal
Reduce response time from 850ms to < 500ms

## Success Criteria
- Response time < 500ms (measured via: curl -w '%{time_total}' http://localhost)
- Throughput >= 150 req/s (measured via: ab -n 1000 http://localhost)
- Memory < 500MB (measured via: ps aux | grep nginx)

## Configuration
max_iterations: 15
max_tokens: 100000
tolerance: "5%"
command_timeout: 300
log_level: "INFO"
verbose: true

## Execution Strategy
Phase 1: Baseline & Analysis (30 min)
- Measure current state
- Identify bottlenecks
- Analyze configuration

Phase 2: Optimization (1h)
- Apply tuning changes
- Monitor impact

Phase 3: Validation (30 min)
- Final measurements
- Verify stability

## Dependencies
- depends_on: []  # No dependencies

## Pause & Resume
pause_on_iteration: false
pause_after_error: true

## Success Mode
success_mode: "iterate_endless"  # oder "partial"

## Multiple Solutions
evaluate_alternatives: true  # Gemini evaluiert mehrere Lösungen

## Tags
tags: ["performance", "nginx", "production"]
```

### Komplexes Beispiel mit Dependencies

```markdown
# Objective: Full Stack Performance Upgrade

## Primary Goal
Upgrade entire stack and achieve 2x performance

## Success Criteria
- Database query time < 100ms
- API response time < 200ms
- Frontend load time < 1s
- Memory usage < 2GB total

## Configuration
max_iterations: 20
max_tokens: 150000
tolerance: "10%"
command_timeout: 600
log_level: "DEBUG"

## Dependencies
- Phase 1: Database Optimization (depends_on: [])
- Phase 2: API Tuning (depends_on: [database_optimization])
- Phase 3: Frontend Optimization (depends_on: [api_tuning])

## Pause & Resume
pause_on_iteration: 5  # Pause nach 5 Iterationen zur Überprüfung
```

---

## 🔄 EXECUTION LOOP (Main Flow)

```
1. LOAD Objective von Markdown
   ↓
2. CHECK Dependencies (warten auf Abhängigkeiten)
   ↓
3. LOOP (Iteration 1-15 oder bis Ziel)
   ├─ 3a. ASSESS: System-State sammeln
   ├─ 3b. BUILD: Gemini-Kontext mit Learnings
   ├─ 3c. CALL: Gemini API (full context window)
   ├─ 3d. PARSE: Action-Plan extrahieren
   ├─ 3e. EXECUTE: Befehle ausführen (max 3x Retry)
   ├─ 3f. EVALUATE: Kriterien via Gemini prüfen
   ├─ 3g. LOG: Status.md + error.log aktualisieren
   ├─ 3h. PERSIST: GitHub Auto-Push (10min)
   └─ 3i. CHECK: Ziel erreicht? Abbruch-Bedingungen?
   ↓
4. FINALIZE: Dashboard.md, Summary, Learnings speichern
   ↓
5. PUSH: Alle Outputs zu GitHub
   ↓
6. EXIT
```

---

## 📊 GITHUB REPOSITORY STRUKTUR

```
objectives-repo/
├── objectives/
│   ├── nginx_optimization.md           ← User schreibt
│   ├── database_upgrade.md
│   └── README.md
│
├── runs/
│   ├── run_001_2024-12-11_15-30/
│   │   ├── status.md                   ← Live aktualisiert (10min)
│   │   ├── error.log                   ← Fehler detailliert
│   │   ├── execution_log.md            ← Alle Schritte
│   │   ├── decisions.json              ← Gemini-Analysen
│   │   └── snapshots/
│   │       ├── before.json             ← System-State vorher
│   │       └── after.json              ← System-State nachher
│   │
│   └── run_002_2024-12-11_16-00/
│
├── learnings/                          ← 40GB Speicher
│   ├── successful_patterns.json
│   ├── failed_approaches.json
│   └── gemini_optimizations.md
│
├── audit.log                           ← Git Commits + Änderungen
└── dashboard.md                        ← Auto-generated (10min Update)
```

---

## 🎯 DASHBOARD.MD AUTO-GENERATION

Wird alle 10 Minuten auto-generiert:

```markdown
# Execution Dashboard

## Current Status
- **Last Update:** 2024-12-11 16:45 UTC
- **Active Objectives:** 3
- **Completed:** 12
- **Failed:** 1
- **Success Rate:** 92%

## Running Objectives

### 1. nginx_optimization (Iteration 8/15)
- Status: RUNNING
- Progress: 53%
- Next Action: Adjust worker processes
- ETA: 2 hours remaining
- [View Details](runs/run_001_2024-12-11_15-30/status.md)

### 2. database_backup (Iteration 3/15)
- Status: PAUSED
- Progress: 20%
- Last Action: Created backup snapshot
- [Resume Execution](runs/run_002_2024-12-11_16-00/status.md)

## Recent Completions
- ✅ security_hardening (Completed in 2h 15m, 10 iterations)
- ✅ ssl_certificate_update (Completed in 45m, 3 iterations)

## Error Summary
- database_migration_failed: Max retries exceeded (3/3)
  [View Error Log](runs/error_001/error.log)

## Performance Metrics
- Total Tokens Used: 2.5M / 5M budget
- Cost: $42 / $100 budget
- Avg Iteration Time: 12 minutes
- Success Rate: 92%

## Next Scheduled Objectives
1. 2024-12-12 09:00 - backup_verification
2. 2024-12-12 12:00 - performance_baseline_test
```

---

## 🔑 CONFIGURATION PARAMETERS

### Objective-spezifische Settings (in Markdown)

```yaml
# Iteration & Token Limits
max_iterations: 15
max_tokens: 100000

# Success Criteria
tolerance: "5%"              # ±5% oder absolute Werte wie "100ms"
success_mode: "iterate_endless"  # oder "partial"

# Execution Control
command_timeout: 300         # Sekunden
max_retries: 3
pause_on_iteration: false    # oder Iteration-Nummer
pause_after_error: true

# Logging & Verbosity
log_level: "INFO"            # "DEBUG", "INFO", "ERROR"
verbose: true

# Advanced
evaluate_alternatives: true  # Gemini evaluiert mehrere Lösungen
validate_only: false         # Dry-Run Mode

# Dependencies
depends_on: []               # ["objective_1", "objective_2"]
```

### Global Settings (.env)

```bash
# GitHub Integration
GITHUB_TOKEN=ghp_xxxxxxxxxx
GITHUB_REPO=owner/objectives-repo
GITHUB_BRANCH=main
AUTO_COMMIT_INTERVAL_MINUTES=10

# Gemini API
GEMINI_API_KEY=xxx
GEMINI_MODEL=gemini-2.5-flash
GEMINI_COST_LIMIT_USD=100
GEMINI_MAX_TOKENS_PER_REQUEST=100000

# System
MEMORY_LIMIT_GB=40
LOG_DIRECTORY=./logs
SNAPSHOT_DIRECTORY=./snapshots

# Execution
SYSTEM_USER=ubuntu
SUDO_ENABLED=true
ROOT_ENABLED=true
```

---

## 📋 STATUS.MD FORMAT (Auto-Generated)

```markdown
# Status: nginx_optimization

**Objective ID:** run_001_2024-12-11_15-30  
**Start Time:** 2024-12-11 15:30:00 UTC  
**Current Iteration:** 8 / 15  
**Elapsed:** 1h 35m  
**Progress:** 53%  
**Status:** RUNNING

## Success Criteria Progress

| Criterion | Target | Current | Status | Tolerance |
|-----------|--------|---------|--------|-----------|
| Response Time | < 500ms | 620ms | ❌ | ±5% |
| Throughput | ≥ 150 req/s | 142 req/s | ❌ | ±5% |
| Memory | < 500MB | 485MB | ✅ | ±5% |

## Last Actions (Iteration 8)

**Command 1:** `grep -c ^processor /proc/cpuinfo`
- Exit Code: 0
- Output: 8
- Duration: 12ms

**Command 2:** `sudo systemctl reload nginx`
- Exit Code: 0
- Duration: 245ms

## Next Steps
Reduce worker connection limit to improve response time

## Learnings Applied
- Pattern: "Reduce worker processes for better response time"
- Success Rate: 80% (4/5 times)

## Errors
None

## System Snapshots
- Before: [snapshot_before.json](snapshots/before.json)
- After: [snapshot_after.json](snapshots/after.json)

---
Last Updated: 2024-12-11 17:05:30 UTC
```

---

## 🚨 ERROR.LOG FORMAT

```
[2024-12-11 16:45:32] ERROR - Iteration 5 Failed
  Command: sudo systemctl restart mysql
  Exit Code: 1
  Stderr: Job for mysql.service failed because the control process exited with error code.
  Stdout: (empty)
  Duration: 3245ms
  Retry Attempt: 1/3
  Next Retry: 2024-12-11 16:46:32

[2024-12-11 17:15:42] CRITICAL - Max Retries Exceeded
  Command: sudo systemctl restart mysql
  Exit Code: 1
  Total Attempts: 3
  Last Error: Service failed to start due to configuration error
  Recommendation: Check MySQL configuration file
  Action: Logged to error.log, continuing with next iteration

[2024-12-11 17:45:12] WARNING - Unexpected Output
  Command: df -h
  Expected: Disk usage output
  Received: df: Permission denied reading block devices
  Gemini Evaluation: "This is a permissions issue, not a disk full issue"
```

---

## 🔐 SECURITY MODEL

**WICHTIG:** Das System hat VOLLSTÄNDIGEN Systemzugriff

```
✅ ENABLED:
- Sudo-Befehle ohne Passwort
- Root-Ausführung
- SSH-Keys
- File Modifications
- System Reboot
- Package Installation/Removal
- Service Management
- Kernel Parameter Changes

⚠️ ASSUMPTIONS:
- System läuft in vertrauenswürdiger Umgebung
- Kein untrusted Code wird ausgeführt
- GitHub Credentials sind geschützt
- Gemini API-Keys sind sicher
```

---

## 📈 LEARNING & OPTIMIZATION SYSTEM

### learnings_store.py (40GB Speicher)

```json
{
  "successful_patterns": [
    {
      "pattern": "Reduce worker processes for better response time",
      "success_rate": 0.8,
      "contexts": [
        "nginx optimization",
        "apache tuning",
        "high-concurrency scenario"
      ],
      "average_iterations_to_success": 2.5
    }
  ],
  "failed_approaches": [
    {
      "approach": "Enable gzip without tuning buffer sizes",
      "failure_rate": 0.6,
      "error_patterns": ["memory issues", "cpu spike"],
      "recommendation": "Always tune buffers with gzip"
    }
  ],
  "objective_history": [
    {
      "objective": "nginx_optimization",
      "completion_time_minutes": 95,
      "iterations": 10,
      "success": true,
      "key_learnings": ["worker count critical", "buffer tuning important"]
    }
  ]
}
```

### Prompt-Optimierung

Prompt wird dynamisch angereichert:

```python
def build_gemini_prompt(objective, iteration, learnings):
    base_prompt = f"""
    You are an autonomous system administrator.
    Objective: {objective.primary_goal}
    
    SUCCESS PATTERNS (from 40GB memory):
    {format_successful_patterns(learnings, top_k=5)}
    
    FAILED APPROACHES (avoid these):
    {format_failed_approaches(learnings, top_k=3)}
    
    Current State:
    {current_system_state}
    
    Your task: Generate next action plan
    """
    
    return base_prompt
```

---

## 🔄 MULTI-OBJECTIVE MANAGEMENT

### objective_scheduler.py

```python
class ObjectiveScheduler:
    def __init__(self):
        self.queue = PriorityQueue()  # Dependencies respektieren
        self.running_objectives = {}
        self.completed_objectives = {}
    
    def add_objective(self, objective_file):
        """Lädt Objective mit Dependencies"""
        spec = ObjectiveParser.parse(objective_file)
        
        # Warte auf Dependencies
        if spec.dependencies:
            for dep in spec.dependencies:
                if not self.is_completed(dep):
                    self.queue.add_wait_condition(spec, dep)
            return
        
        # Unabhängiges Objective → sofort ausführen
        self.queue.add(spec, priority=spec.priority)
    
    def run_all(self):
        """Executes all objectives respecting dependencies"""
        while not self.queue.empty():
            objective = self.queue.get()
            success = asyncio.run(self.execute(objective))
            
            if success:
                self.completed_objectives[objective.id] = True
                # Benachrichtige wartende Objectives
                self.queue.notify_completion(objective.id)
            else:
                # Bei Fehler dokumentieren, nicht weitermachen
                self.log_failure(objective)
                break  # Sequenzielle Abhängigkeiten!
```

---

## 🔗 GITHUB INTEGRATION

### Automatischer Commit alle 10 Minuten

```python
async def auto_push_to_github():
    """Pushed status.md, error.log, dashboard.md zu GitHub"""
    while True:
        await asyncio.sleep(600)  # 10 Minuten
        
        # Commit aktuelle Änderungen
        git_client.add(["status.md", "error.log", "dashboard.md"])
        git_client.commit(
            f"Auto-update: Iteration {current_iteration}, "
            f"Progress {progress}%"
        )
        git_client.push()
```

### Audit Trail

```
commit 1a2b3c4 - Auto-update: Iteration 3, Progress 20%
commit 9d8c7b6 - Auto-update: Iteration 2, Progress 13%
commit 5e4f3g2 - Objective started: nginx_optimization
```

---

## 🧪 VALIDATION & DRY-RUN MODE

### validate_only: true

```python
if objective.validate_only:
    # Keine Befehle ausführen
    # Aber: Pläne generieren und validieren
    
    action_plan = await gemini_client.generate_plan()
    
    # Validierung:
    # 1. Syntax korrekt?
    # 2. Befehle existieren?
    # 3. Durchführbar?
    
    report = {
        "plan": action_plan,
        "validity": "OK",
        "estimated_success": 0.85,
        "estimated_duration": "2h 15m"
    }
    
    return report
```

---

## 📞 IMPLEMENTATION CHECKLIST FOR JULES

### Phase 1: Core Setup (Days 1-3)

- [ ] **objective_parser.py**
  - Markdown-Parsing mit Regex
  - Alle Felder extrahieren
  - Pydantic ObjectiveSpec Model

- [ ] **models.py**
  - ObjectiveSpec
  - ExecutionStatus
  - ActionPlan
  - ExecutionResult
  - SystemState

- [ ] **config.py**
  - Settings von .env laden
  - Defaults definieren
  - Validation

### Phase 2: Core Loop (Days 4-7)

- [ ] **objective_runner.py**
  - Main execution loop
  - Iteration logic
  - Termination conditions
  - Status tracking

- [ ] **state_assessor.py**
  - System metrics sammeln
  - Before/After snapshots
  - Performance data

- [ ] **context_manager.py**
  - Gemini-Prompt building
  - History management
  - Learning integration

### Phase 3: Execution (Days 8-10)

- [ ] **action_executor.py**
  - Befehl-Ausführung
  - Full sudo/root support
  - Retry logic (3x)
  - Timeout handling

- [ ] **criteria_evaluator.py**
  - Gemini-basierte Evaluation
  - Tolerance handling
  - Metric parsing

- [ ] **retry_handler.py**
  - Max 3 Retries
  - Error logging
  - Decision tree

### Phase 4: Reporting (Days 11-13)

- [ ] **markdown_reporter.py**
  - Status.md updates
  - Error.log writing
  - Snapshot management

- [ ] **dashboard_generator.py**
  - Auto-generate dashboard.md
  - Performance charts (as markdown tables)
  - Summary statistics

- [ ] **github_publisher.py**
  - 10-minute auto-push
  - Commit messages
  - Branch management

### Phase 5: Advanced Features (Days 14-15)

- [ ] **objective_scheduler.py**
  - Multi-objective queue
  - Dependency resolution
  - Parallel execution (for independent)

- [ ] **learnings_store.py**
  - 40GB memory management
  - Pattern extraction
  - History persistence

- [ ] **token_manager.py**
  - Token counting
  - Cost tracking
  - Budget enforcement

### Phase 6: Testing & Integration (Days 16-20)

- [ ] Unit tests für jedes Modul
- [ ] Integration tests
- [ ] Error scenario testing
- [ ] GitHub integration testing
- [ ] Gemini API testing

---

## 🚀 DEPLOYMENT

### 1. Environment Setup

```bash
git clone https://github.com/philibertschlutzki/gemini_ubuntu_cli.git
cd gemini_ubuntu_cli
git checkout -b v2-objectives

# Python Environment
python3.10 -m venv venv
source venv/bin/activate

# Dependencies
pip install -r requirements.txt
```

### 2. Configuration

```bash
cp .env.example .env

# Edit .env with:
GITHUB_TOKEN=ghp_xxxxxxxxxx
GITHUB_REPO=owner/objectives-repo
GEMINI_API_KEY=xxx
GEMINI_COST_LIMIT_USD=100
```

### 3. Start Execution

```bash
# Single objective
python -m src.cli main objectives/nginx_optimization.md

# All objectives in queue
python -m src.cli main run-all
```

---

## 📊 SUCCESS METRICS

MVP wird erfolgreich, wenn:

```
✅ Objectives in Markdown definierbar
✅ Closed-Loop läuft 15 Iterationen
✅ Status.md aktualisiert sich live (10min Push)
✅ Gemini-Kontext vollständig über alle Iterationen
✅ GitHub Dashboard funktioniert
✅ Fehlerbehandlung & Logging robust
✅ Performance-Metriken erfasst
✅ Learnings gespeichert & wiederverwendet
✅ Multi-Objective mit Dependencies
✅ All Tests grün
```

---

## 📚 DOKUMENTATION LINKS

Detaillierte Spezifikationen:

1. **umgestaltungsplan.md** - Architektur-Details
2. **implementation-guide.md** - Code-Pseudocode
3. **critical-questions.md** - Alle Fragen & Antworten

---

**Status:** ✅ **READY FOR IMPLEMENTATION BY JULES**

**Nächster Schritt:** Start Phase 1 - Core Setup

---

*Document Version: 2.0*  
*Last Updated: 2025-12-11*  
*Product Owner: [Approved]*
