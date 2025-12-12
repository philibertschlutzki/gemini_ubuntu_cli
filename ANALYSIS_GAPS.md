# DIFFERENZANALYSE: Repository vs. IMPLEMENTATION_SPEC v2.0

**Datum:** 12. Dezember 2025  
**Status:** Vollständig geprüft  
**Zielentwickler:** Jules

---

## 📊 EXECUTIVE SUMMARY

Das Repository hat **~60% der erforderlichen Funktionalität** implementiert.

| Kategorie | Status | Vollständigkeit |
|-----------|--------|-----------------|
| **Dateistruktur** | ✅ | 95% |
| **Core Module** | ⚠️ | 40% |
| **Execution** | ⚠️ | 35% |
| **Reporting & GitHub** | ❌ | 20% |
| **Learning System** | ⚠️ | 45% |
| **Testing** | ❌ | 0% |
| **CLI & Main** | ❌ | 10% |

---

## 🔍 DETAILLIERTE ANALYSE

### PHASE 1: CORE SETUP - Dateistruktur ✅ (95%)

#### ✅ IMPLEMENTIERT
- `src/core/objective_parser.py` - Markdown-Parser existiert
- `src/shared/models.py` - Pydantic Models vorhanden
- `src/shared/config.py` - Config-Handling existiert
- `src/shared/logger.py` - Logging-Setup implementiert
- Verzeichnisstruktur komplett (core, execution, reporting, ai, learning, cli, shared)

#### ⚠️ UNVOLLSTÄNDIG
- **objective_parser.py**: Parsing funktioniert grundlegend, aber:
  - ❌ `tolerance` Parameter nicht korrekt geparst (nur Regex, keine Toleranz-Validierung)
  - ❌ `evaluate_alternatives` nicht extrahiert
  - ❌ `pause_on_iteration` Logik fehlt
  - ⚠️ Dependency-Parsing vorhanden, aber nicht getestet

- **models.py**: 
  - ✅ ObjectiveSpec vorhanden
  - ❌ `ExecutionStatus` Enum fehlt (nur Strings)
  - ❌ `ActionPlan` Model unvollständig
  - ❌ `SystemState` Snapshot-Format nicht definiert
  - ❌ Pydantic Validatoren für Success Criteria fehlen

- **config.py**:
  - ✅ .env Laden funktioniert
  - ❌ Settings-Validation fehlt
  - ❌ GEMINI_COST_LIMIT_USD nicht validiert
  - ❌ AUTO_COMMIT_INTERVAL_MINUTES nicht genutzt

---

### PHASE 2: CORE LOOP - Objective Runner ⚠️ (40%)

#### ✅ IMPLEMENTIERT
- `src/core/objective_runner.py` existiert mit Basic-Struktur
- `src/core/state_assessor.py` existiert mit Systemmetrik-Sammlung
- `src/core/context_manager.py` existiert mit Prompt-Kontexten

#### ❌ KRITISCH FEHLEND

**objective_runner.py - Hauptschleife unvollständig:**
```
✅ Basic Class-Struktur
✅ `__init__` mit Dependency-Injection
⚠️ `run()` Methode existiert, aber:
  ❌ Iteration-Counter nicht korrekt implementiert
  ❌ `max_iterations` wird nicht respektiert
  ❌ Termination-Bedingungen nicht implementiert:
    - ❌ "Ziel erreicht?" Check
    - ❌ Timeout-Handling
    - ❌ Fehler-Abbruch-Logik
  ❌ Status.md wird nicht aktualisiert (10min Auto-Push)
  ❌ Pause/Resume Logic komplett fehlend
  
❌ Iteration Loop (3a-3i) nicht implementiert:
  - ❌ 3a: ASSESS - state_assessor.get_state() nicht genutzt
  - ❌ 3b: BUILD - context_manager.build_context() nicht vollständig
  - ❌ 3c: CALL - Gemini API wird aufgerufen, aber Response-Handling minimal
  - ❌ 3d: PARSE - Action-Plan Parsing unvollständig
  - ❌ 3e: EXECUTE - action_executor.execute() vorhanden aber fehlerhaft
  - ❌ 3f: EVALUATE - criteria_evaluator.evaluate() nicht integriert
  - ❌ 3g: LOG - Logging zu spärlich
  - ❌ 3h: PERSIST - GitHub Auto-Push nicht implementiert
  - ❌ 3i: CHECK - Success-Check nicht vollständig
```

**state_assessor.py - Zustandserkennung unvollständig:**
```
✅ get_system_state() Methode existiert
✅ Basis-Metriken sammeln
⚠️ ABER:
  ❌ `before.json` Snapshot beim Start nicht erstellt
  ❌ `after.json` Snapshot am Ende nicht erstellt
  ❌ System-State in ObjectiveRunner nicht gespeichert
  ❌ Performance-Delta nicht berechnet
```

**context_manager.py - Kontext-Management unvollständig:**
```
✅ build_gemini_prompt() Methode existiert
✅ Learning-Integration ansatzweise vorhanden
⚠️ ABER:
  ❌ 40GB Memory Management nicht implementiert
  ❌ Learnings nicht in Prompt integriert
  ❌ Context-Window Tracking fehlt
  ❌ max_tokens Parameter nicht respektiert
  ❌ Token-Counting nicht implementiert
```

---

### PHASE 3: EXECUTION - Befehl-Ausführung ⚠️ (35%)

#### ✅ IMPLEMENTIERT
- `src/execution/action_executor.py` - Execute-Methode vorhanden
- `src/execution/criteria_evaluator.py` - Kriterium-Bewertung existiert
- `src/execution/retry_handler.py` - Retry-Logik vorhanden

#### ❌ KRITISCH FEHLEND

**action_executor.py:**
```
✅ execute_action() Methode vorhanden
⚠️ ABER:
  ❌ Sudo-Befehle: Funktioniert mit Standard-Shell, aber:
    - ❌ Passwort-freie sudo nicht konfiguriert
    - ❌ Root-Befehle nicht getestet
    - ❌ SSH-Keys nicht berücksichtigt
  ❌ Command Timeout (command_timeout) nicht implementiert
  ❌ Output-Parsing minimal:
    - ❌ stderr/stdout nicht separat erfasst
    - ❌ Exit-Code nicht korrekt genutzt
  ❌ Error-Handling zu minimal:
    - ❌ Unexpected Output Detection fehlt
    - ❌ Gemini-Entscheidung bei Fehlern nicht implementiert
```

**criteria_evaluator.py:**
```
✅ evaluate_criteria() Methode vorhanden
✅ Toleranzberechnung ansatzweise
⚠️ ABER:
  ❌ Tolerance-Parsing falsch (nur Prozentzeichen, keine Absolutwerte)
  ❌ Gemini-Evaluierung nicht implementiert:
    - ❌ "Ist Kriterium erfüllt?" - Gemini wird NICHT gefragt
    - ❌ Tolerance-Prüfung nur hardcoded ±5%
  ❌ Success Criteria Matching-Logik:
    - ❌ Metric-Extraction aus Commands nicht implementiert
    - ❌ Regex-Patterns nicht dynamisch
  ❌ Partial Success nicht unterstützt
```

**retry_handler.py:**
```
✅ Retry-Logik existiert
⚠️ ABER:
  ❌ max_retries (3x) nicht vollständig:
    - ✅ Counter vorhanden
    - ❌ Exponential Backoff nicht implementiert
    - ❌ Error-Logging nicht vollständig
  ❌ Integration in action_executor unvollständig
  ❌ Retry-Entscheidung von Gemini nicht implementiert
```

---

### PHASE 4: REPORTING - Status & GitHub ❌ (20%)

#### ⚠️ TEILWEISE IMPLEMENTIERT
- `src/reporting/markdown_reporter.py` - Existiert, aber minimal
- `src/reporting/dashboard_generator.py` - Skeleton nur
- `src/reporting/error_logger.py` - Basic Logging
- `src/reporting/github_publisher.py` - GitHub Integration ansatzweise

#### ❌ KRITISCH FEHLEND

**markdown_reporter.py - Status.md Generation:**
```
✅ Update-Struktur existiert
⚠️ ABER:
  ❌ Status.md Template nicht nach Spezifikation:
    - ❌ "Success Criteria Progress" Tabelle nicht implementiert
    - ❌ "Last Actions" mit Command-Details fehlt
    - ❌ "Learnings Applied" nicht genutzt
    - ❌ "System Snapshots" Links nicht erstellt
  ❌ Live-Updates (10min) nicht implementiert:
    - ❌ Scheduler/Timer nicht vorhanden
    - ❌ Asynchrone Aktualisierung nicht im Runner
  ❌ Status-Transitions nicht dokumentiert
```

**dashboard_generator.py - Dashboard.md Generation:**
```
❌ FAST LEER - Nur Skeleton
Erforderlich:
  - [ ] Current Status Summary (Active, Completed, Failed)
  - [ ] Running Objectives Table mit Iteration-Progress
  - [ ] Recent Completions List
  - [ ] Error Summary Section
  - [ ] Performance Metrics Table
  - [ ] Next Scheduled Objectives
  - Auto-Generation alle 10 Minuten (mit Timer)
```

**error_logger.py - Fehlerprotokollierung:**
```
✅ Log-Struktur vorhanden
⚠️ ABER:
  ❌ Format nicht nach Spezifikation:
    - ❌ Timestamp-Format: [YYYY-MM-DD HH:MM:SS] fehlt
    - ❌ Error-Level (ERROR, CRITICAL, WARNING) nicht konsistent
    - ❌ Retry-Information nicht vollständig
    - ❌ Recommendation-Field fehlt
  ❌ Integration in action_executor:
    - ❌ Retry-Attempts nicht geloggt
    - ❌ Max-Retries-Exceeded nicht dokumentiert
    - ❌ Gemini-Recommendations nicht erfasst
```

**github_publisher.py - GitHub Integration:**
```
✅ GitHub Client vorhanden
✅ Commit-Funktionalität ansatzweise
⚠️ ABER:
  ❌ Auto-Push nicht implementiert:
    - ❌ 10-Minuten Timer nicht vorhanden (async Task)
    - ❌ Datei-Selection nicht spezifisch:
      - ❌ status.md
      - ❌ error.log
      - ❌ dashboard.md
      - ❌ snapshots/before.json
      - ❌ snapshots/after.json
    - ❌ Commit-Messages nicht nach Pattern
    - ❌ Push-Fehlerbehandlung minimal
  ❌ Repository-Structure nicht erstellt:
    - ❌ runs/ Verzeichnis mit Timestamp-Subdirs nicht erstellt
    - ❌ learnings/ Verzeichnis nicht erstellt
    - ❌ .gitignore für Runs nicht angepasst
  ❌ Audit-Trail (Git History) nicht dokumentiert
```

---

### PHASE 5: LEARNING SYSTEM ⚠️ (45%)

#### ✅ IMPLEMENTIERT
- `src/learning/learnings_store.py` - Existiert mit JSON-Struktur
- `src/learning/pattern_extractor.py` - Pattern-Extraktion ansatzweise
- `src/learning/prompt_optimizer.py` - Optimierung ansatzweise

#### ❌ KRITISCH FEHLEND

**learnings_store.py - 40GB Memory Management:**
```
✅ JSON-Struktur vorhanden
⚠️ ABER:
  ❌ 40GB Memory nicht nutzbar:
    - ❌ Kein In-Memory Store (nur File-basiert)
    - ❌ Lading-Strategie nicht implementiert (Loading all at once)
    - ❌ Memory-Limits nicht überwacht
  ❌ Datenstruktur unvollständig:
    - ✅ successful_patterns mit success_rate
    - ❌ ABER: Kontext-spezifische Pattern-Matching fehlt
    - ⚠️ failed_approaches vorhanden, aber nicht genutzt
    - ⚠️ objective_history nur partiell
  ❌ Persistierung:
    - ❌ Auto-Save nach jeder Iteration nicht implementiert
    - ❌ Inkrementielles Update nicht vorhanden
    - ❌ Backup-Strategie fehlt
  ❌ Integration in PromptBuilder:
    - ❌ Top-K Patterns-Selection nicht implementiert
    - ❌ Pattern-Ranking nicht intelligent
    - ❌ Failure-Avoidance nicht genutzt
```

**pattern_extractor.py:**
```
✅ Basis-Struktur vorhanden
⚠️ ABER:
  ❌ Pattern-Definition unklar:
    - ❌ Wie werden "Successful Patterns" definiert?
    - ❌ Gemini-Analyse nicht implementiert
    - ❌ Kontext-Extraction zu simpel
  ❌ Success-Rate-Calculation:
    - ❌ Historical Data nicht ausgewertet
    - ❌ Kontextuelle Relevanz nicht berücksichtigt
  ❌ Integration mit objective_runner:
    - ❌ Nach jeder erfolgreichen Iteration nicht genutzt
    - ❌ Gemini-Pattern-Analysis nicht aufgerufen
```

**prompt_optimizer.py:**
```
✅ Skeleton vorhanden
⚠️ ABER:
  ❌ Dynamische Prompt-Anpassung nicht implementiert:
    - ❌ Learnings nicht in Prompt integriert
    - ❌ Failed-Approach-Avoidance nicht genutzt
    - ❌ Success-Pattern-Hints nicht hinzugefügt
  ❌ Prompt-Template Evolution nicht vorhanden
  ❌ Effektivitäts-Tracking nicht implementiert
```

---

### PHASE 6: AI INTEGRATION ⚠️ (50%)

#### ✅ IMPLEMENTIERT
- `src/ai/gemini_async.py` - Async API-Calls vorhanden
- `src/ai/prompt_builder.py` - Prompt-Building
- `src/ai/token_manager.py` - Token-Limit Handling
- `src/ai/cost_tracker.py` - Cost Tracking

#### ⚠️ UNVOLLSTÄNDIG

**gemini_async.py:**
```
✅ API-Call Struktur
⚠️ ABER:
  ❌ Full Context-Window nicht genutzt:
    - ❌ Gemini-2.5-Flash nicht spezifiziert
    - ❌ max_tokens nicht respektiert
    - ❌ History nicht beibehalten über Iterationen
  ❌ Response-Parsing minimal:
    - ❌ JSON extraction nicht robust
    - ❌ Fallback-Strategien fehlen
    - ❌ Error-Handling zu simpel
  ❌ Streaming nicht implementiert (für Live-Updates)
```

**prompt_builder.py:**
```
✅ Basic Structure
⚠️ ABER:
  ❌ Kontext-Anreicherung unvollständig:
    - ❌ System-State nicht integriert
    - ❌ Learnings nicht inkludiert (siehe Phase 5)
    - ❌ Error-History nicht genutzt
    - ❌ Success-Patterns nicht referenziert
  ❌ Prompt-Template nicht optimiert für lange Kontexte
  ❌ Dynamic Few-Shot Examples nicht implementiert
```

**token_manager.py & cost_tracker.py:**
```
✅ Struktur vorhanden
⚠️ ABER:
  ❌ Token-Counting nicht vollständig:
    - ❌ Input-Token nicht genau erfasst
    - ❌ Output-Token nicht nach Antwort gemessen
    - ❌ Cumulative Tracking nicht implementiert
  ❌ Cost-Limit Enforcement fehlt:
    - ❌ GEMINI_COST_LIMIT_USD nicht respektiert
    - ❌ Abbruch bei Limit nicht implementiert
  ❌ Reporting:
    - ❌ Token-Stats nicht in dashboard.md
    - ❌ Cost-Analysis nicht dokumentiert
```

---

### PHASE 7: MULTI-OBJECTIVE MANAGEMENT ❌ (0%)

#### ❌ NICHT IMPLEMENTIERT

**objective_scheduler.py - Dependency Resolution:**
```
⚠️ Skeleton vorhanden, aber NICHT FUNKTIONAL
  ❌ Queue-System nicht implementiert
  ❌ Dependency-Resolution nicht implementiert:
    - ❌ depends_on Parsing nicht genutzt
    - ❌ Waiting-Logik nicht implementiert
    - ❌ Completion-Notification nicht vorhanden
  ❌ Parallel-Execution nicht unterstützt:
    - ❌ Independent Objectives nicht erkannt
    - ❌ Concurrent Execution nicht möglich
    - ❌ Resource-Locking nicht vorhanden
  ❌ Integration in main.py nicht vorhanden
    - ❌ `run-all` Command nicht implementiert
```

---

### PHASE 8: CLI & MAIN ❌ (10%)

#### ❌ KRITISCH UNVOLLSTÄNDIG

**src/cli/main.py:**
```
✅ Basic CLI-Struktur mit Click
⚠️ ABER:
  ❌ Commands nicht implementiert:
    - ⚠️ Single objective execution skizziert, aber nicht getestet
    - ❌ `run-all` Command fehlt komplett
    - ❌ Status/Dashboard Commands fehlen
    - ❌ Pause/Resume Commands fehlen
    
  ❌ Entry Point nicht robust:
    - ❌ Error-Handling minimal
    - ❌ Usage-Instructions nicht dokumentiert
    - ❌ Help-Texte nicht vollständig
    
  ❌ Integration mit objektiveRunner:
    - ❌ Abhängigkeiten nicht injiziert
    - ❌ Config-Loading nicht vollständig
    - ❌ Logging-Setup nicht aufgerufen
```

---

### PHASE 9: TESTING ❌ (0%)

#### ❌ KEINE TESTS VORHANDEN

```
❌ tests/ Verzeichnis LEER
Erforderlich:
  - [ ] tests/test_objective_parser.py
    - [ ] Markdown-Parsing
    - [ ] Parameter-Extraction
    - [ ] Dependency-Resolution
    
  - [ ] tests/test_objective_runner.py
    - [ ] Iteration-Loop
    - [ ] Termination-Conditions
    - [ ] Status-Transitions
    
  - [ ] tests/test_action_executor.py
    - [ ] Command-Execution
    - [ ] Sudo-Handling
    - [ ] Timeout-Handling
    
  - [ ] tests/test_criteria_evaluator.py
    - [ ] Tolerance-Calculation
    - [ ] Success-Detection
    
  - [ ] tests/test_gemini_async.py
    - [ ] API-Calls
    - [ ] Response-Parsing
    - [ ] Error-Handling
    
  - [ ] tests/test_github_publisher.py
    - [ ] Auto-Push
    - [ ] Commit-Creation
    - [ ] File-Management
    
  - [ ] tests/test_learnings_store.py
    - [ ] Pattern-Extraction
    - [ ] Storage/Retrieval
    
  - [ ] integration_tests/
    - [ ] Full-Flow Test
    - [ ] Multi-Objective Test
    - [ ] Error-Recovery Test
```

---

## 🎯 PRIORISIERTE TODO-LISTE FÜR JULES

### 🔴 KRITISCH (Sofort, Day 1-3)

#### 1. **objective_runner.py - Komplette Überholung**
   ```python
   FEHLT:
   - [ ] Iteration Loop (3a-3i) komplett implementieren
   - [ ] max_iterations respektieren
   - [ ] Termination-Bedingungen:
       - [ ] "Ziel erreicht?" Logik
       - [ ] Timeout-Handling
       - [ ] Error-Abbruch
   - [ ] Status.md wird nach jeder Iteration aktualisiert
   - [ ] GitHub Push alle 10 Minuten (asyncio.Task)
   - [ ] Pause/Resume Logik (pause_on_iteration, pause_after_error)
   ```

#### 2. **Gemini-Integration vollständig machen**
   ```python
   FEHLT:
   - [ ] context_manager.py: 40GB Memory nicht genutzt
   - [ ] Learnings in Prompt integrieren
   - [ ] Response-Parsing robust machen
   - [ ] Error-Handling bei API-Ausfällen
   - [ ] Token-Limit enforcement
   - [ ] Cost-Limit enforcement (GEMINI_COST_LIMIT_USD)
   ```

#### 3. **action_executor.py - Fehlerbehandlung**
   ```python
   FEHLT:
   - [ ] Command Timeout implementieren (command_timeout)
   - [ ] Output Parsing verbessern:
       - [ ] stderr/stdout Separation
       - [ ] Exit-Code Handling
   - [ ] Unexpected Output Detection
   - [ ] Gemini-Entscheidung bei Fehlern ("Sollte ich retry?")
   - [ ] Sudo/Root-Befehle testen
   ```

#### 4. **criteria_evaluator.py - Gemini-Integration**
   ```python
   FEHLT:
   - [ ] Tolerance-Parsing korrekt (Absolutwerte wie "100ms", nicht nur %)
   - [ ] Gemini-Evaluierung: "Ist Kriterium erfüllt?"
   - [ ] Partial Success Handling (success_mode)
   - [ ] Dynamic Metric-Extraction
   ```

### 🟠 HOCH (Day 4-6)

#### 5. **Reporting komplett machen**
   ```python
   FEHLT:
   - [ ] status.md Template nach Spec
   - [ ] dashboard.md Auto-Generation (Timer, alle 10min)
   - [ ] error.log Format nach Spec
   - [ ] GitHub Publisher:
       - [ ] Auto-Push alle 10min
       - [ ] Runs/ Verzeichnis-Struktur
       - [ ] Snapshots (before.json, after.json)
       - [ ] Audit-Trail (Git History)
   ```

#### 6. **Learning System implementieren**
   ```python
   FEHLT:
   - [ ] learnings_store.py: 40GB In-Memory optimieren
   - [ ] pattern_extractor.py: Gemini-Analyse
   - [ ] prompt_optimizer.py: Learnings in Prompt
   - [ ] Success-Pattern-Hint-Generierung
   - [ ] Failure-Avoidance-Patterns
   ```

#### 7. **Multi-Objective Support**
   ```python
   FEHLT:
   - [ ] objective_scheduler.py: Dependency-Resolution
   - [ ] Queue-System
   - [ ] Parallel-Execution (unabhängige Objectives)
   - [ ] run-all Command
   ```

### 🟡 MITTEL (Day 7-10)

#### 8. **Testing implementieren**
   ```python
   FEHLT:
   - [ ] Unit-Tests alle Module
   - [ ] Integration-Tests
   - [ ] Error-Scenario-Tests
   - [ ] E2E-Test (Full Flow)
   ```

#### 9. **CLI robustmachen**
   ```python
   FEHLT:
   - [ ] Commands testen
   - [ ] Error-Messages
   - [ ] Usage-Documentation
   - [ ] Help-Texte
   ```

---

## 📋 KONKRETE IMPLEMENTIERUNGS-PROMPTS FÜR JULES

### PROMPT 1: objective_runner.py - Main Loop

```markdown
**Ziel:** Implementiere die komplette Iteration-Loop für objective_runner.py

**Anforderungen:**
1. Ersetze die current run() Methode mit folgendem Flow (aus IMPLEMENTATION_SPEC):
   - 3a. ASSESS: Rufe state_assessor.get_state() auf
   - 3b. BUILD: Rufe context_manager.build_context() mit Learnings auf
   - 3c. CALL: Rufe gemini_async.call_gemini() auf
   - 3d. PARSE: Extrahiere Action-Plan aus Response
   - 3e. EXECUTE: Rufe action_executor.execute_actions() auf
   - 3f. EVALUATE: Rufe criteria_evaluator.evaluate_all_criteria() auf
   - 3g. LOG: Aktualisiere Status über markdown_reporter
   - 3h: Pushe alle 10 Minuten zu GitHub
   - 3i. CHECK: Prüfe ob Ziel erreicht oder max_iterations

2. Implementiere:
   - max_iterations respektieren (abbrechen bei i >= max_iterations)
   - Termination-Bedingungen:
     - ✅ success: Alle Kriterien erfüllt → speichern + exit
     - ❌ max_iterations erreicht → error.log + exit
     - ❌ Fehler (Exception): → error.log + exit
     - ⏸️ pause_on_iteration: Pause nach iteration N
     - ⏸️ pause_after_error: Pause bei Fehler
   
3. GitHub Auto-Push:
   - Nutze github_publisher mit 10-Minuten Timer (asyncio.sleep(600))
   - Push status.md, error.log, dashboard.md, snapshots/

4. Fehlernachverfolgung:
   - Jede Exception → error_logger.log_error()
   - Continue bei Retry-Bedingungen, exit bei kritisch

5. Asynchrone Execution:
   - Nutze asyncio für Gemini-Calls
   - Non-blocking Push zu GitHub

**Validierung:**
- [ ] Loop läuft 15 Iterationen
- [ ] Status.md wird nach jeder Iteration aktualisiert
- [ ] GitHub Push erfolgt alle 10 Minuten
- [ ] max_iterations wird respektiert
```

### PROMPT 2: Gemini Integration - Learning & Context

```markdown
**Ziel:** Integriere Learnings & Full Context in Gemini-Calls

**In context_manager.py:**
1. Implementiere build_context():
   - Lade Top-5 Successful Patterns aus learnings_store
   - Lade Top-3 Failed Approaches aus learnings_store
   - Integriere in Prompt mit Format:
     ```
     SUCCESS PATTERNS (nutze diese):
     - Pattern: Reduce worker processes for better response time
       Success Rate: 80% (4/5 times)
     
     FAILED APPROACHES (vermeide diese):
     - Approach: Enable gzip without tuning buffer sizes
       Failure Rate: 60%
     ```

2. Respektiere max_tokens Parameter aus objective
   - Gemini sollte nicht mehr als objective.max_tokens verwenden
   - Token-Counting nach jedem API-Call

3. History Management:
   - Behalte conversation-history über alle Iterationen
   - Nutze Gemini-2.5-Flash full context window

**In token_manager.py:**
1. Implementiere Token-Counting:
   - Input-Tokens zählen
   - Output-Tokens nach Response zählen
   - Cumulative sum speichern

2. Enforce max_tokens:
   - Bei Überschreitung: Log warning
   - Bei objective.max_tokens: Abort mit Error

**In cost_tracker.py:**
1. Implementiere Cost-Calculation:
   - Input-Tokens * $0.075/1M
   - Output-Tokens * $0.30/1M
   - Cumulative tracking

2. Enforce GEMINI_COST_LIMIT_USD:
   - Bei Überschreitung: Abort mit Error-Message

**Validierung:**
- [ ] Learnings erscheinen im Gemini-Prompt
- [ ] Token-Limit wird respektiert
- [ ] Cost-Limit wird respektiert
- [ ] Context bleibt über Iterationen
```

### PROMPT 3: Status.md & Dashboard Generation

```markdown
**Ziel:** Implementiere korrektes Status.md Template nach Spec

**In markdown_reporter.py:**
1. Generiere status.md mit dieser Struktur:
   ```markdown
   # Status: {objective_name}
   
   **Objective ID:** {run_id}
   **Start Time:** {start_time}
   **Current Iteration:** {iteration} / {max_iterations}
   **Elapsed:** {duration}
   **Progress:** {percentage}%
   **Status:** RUNNING | COMPLETED | FAILED | PAUSED
   
   ## Success Criteria Progress
   | Criterion | Target | Current | Status | Tolerance |
   |-----------|--------|---------|--------|-----------|
   | {name} | {target} | {current} | ✅/❌ | {tolerance} |
   
   ## Last Actions (Iteration {N})
   **Command 1:** {cmd}
   - Exit Code: {code}
   - Output: {output}
   - Duration: {ms}ms
   
   ## Next Steps
   {gemini_next_steps}
   
   ## Learnings Applied
   - Pattern: {pattern_name}
   - Success Rate: {rate}%
   
   ## System Snapshots
   - Before: [snapshot_before.json](snapshots/before.json)
   - After: [snapshot_after.json](snapshots/after.json)
   
   Last Updated: {timestamp}
   ```

2. Auto-Update nach jeder Iteration:
   - Rufe update_status() nach 3f (Evaluation) auf
   - Schreibe zu runs/{run_id}/status.md

**In dashboard_generator.py:**
1. Auto-Generate dashboard.md (alle 10min):
   ```markdown
   # Execution Dashboard
   
   ## Current Status
   - **Last Update:** {timestamp}
   - **Active Objectives:** {count}
   - **Completed:** {count}
   - **Failed:** {count}
   - **Success Rate:** {%}
   
   ## Running Objectives
   ### 1. {name} (Iteration {X}/{max})
   - Status: RUNNING
   - Progress: {%}
   - Next Action: {action}
   - ETA: {hours}h remaining
   
   ## Recent Completions
   - ✅ {name} (Completed in {time}, {iterations} iterations)
   
   ## Error Summary
   - {name}: {error_count} errors
   
   ## Performance Metrics
   | Metric | Value |
   |--------|-------|
   | Tokens Used | {count} / {max} |
   | Cost | ${amount} / ${budget} |
   | Avg Iteration Time | {mins}m |
   | Success Rate | {%} |
   ```

2. Nutze async Task mit 10min Timer:
   ```python
   async def auto_generate_dashboard():
       while True:
           await asyncio.sleep(600)  # 10 Minuten
           generate_dashboard()
           github_publisher.push_file('dashboard.md')
   ```

**Validierung:**
- [ ] status.md wird nach jeder Iteration aktualisiert
- [ ] dashboard.md wird alle 10 Minuten generiert
- [ ] Alle erforderlichen Felder sind vorhanden
- [ ] Formatierung ist Markdown-korrekt
```

### PROMPT 4: GitHub Publisher - Auto-Push

```markdown
**Ziel:** Implementiere Auto-Push alle 10 Minuten zu GitHub

**In github_publisher.py:**
1. Implementiere async auto_push():
   - Alle 10 Minuten (600 Sekunden):
     - Kommit: status.md, error.log, dashboard.md, snapshots/
     - Commit-Message: "Auto-update: Iteration {i}, Progress {%}%"
     - Push zu GITHUB_BRANCH

2. Repository-Struktur erstellen:
   - runs/{run_id}/ (mit Timestamp: run_001_2024-12-11_15-30)
     - status.md
     - error.log
     - execution_log.md
     - decisions.json
     - snapshots/
       - before.json
       - after.json
   - learnings/
     - successful_patterns.json
     - failed_approaches.json
   - dashboard.md (Root)
   - audit.log (Root)

3. Fehlerbehandlung:
   - Bei Push-Fehler: Log zu error_logger
   - Retry-Logik (max 3x)

4. Integration in objective_runner:
   - Starte auto_push() Task am Anfang
   - Stoppe Task beim Completion/Failure

**Validierung:**
- [ ] Files werden zu GitHub gepusht
- [ ] Alle 10 Minuten
- [ ] Verzeichnis-Struktur korrekt
- [ ] Commit-Messages aussagekräftig
```

### PROMPT 5: Learning System - Pattern Extraction

```markdown
**Ziel:** Implementiere intelligente Pattern-Extraktion aus erfolgreichen Iterationen

**In pattern_extractor.py:**
1. Nach jeder erfolgreichen Iteration:
   - Analysiere die erfolgten Actions
   - Extrahiere Patterns mit Gemini:
     ```
     Prompt an Gemini:
     "Objective: {objective_goal}
     Aktion die funktioniert hat: {action_description}
     Ergebnis: {metrics_improvement}
     
     Generiere ein 'erfolgreiche Pattern' aus dieser Aktion.
     Format: Kurzer Name, Beschreibung, Bedingungen"
     ```

2. Speichere im learnings_store:
   ```json
   {
     "pattern": "Reduce worker processes for better response time",
     "success_rate": 0.8,
     "contexts": ["nginx", "high-concurrency"],
     "average_iterations_to_success": 2.5,
     "created_timestamp": "2024-12-11T16:30:00Z",
     "last_used": "2024-12-11T16:45:00Z"
   }
   ```

3. Für Failed Approaches:
   - Nach Max-Retries Exception:
   - Extrahiere Failure-Pattern
   - Speichere mit Avoid-Flag

**In prompt_optimizer.py:**
1. Bei nächstem Iteration:
   - Lade Top-5 Successful Patterns
   - Lade Top-3 Failed Approaches
   - Integriere in Gemini-Prompt
   - Hint Gemini: "Diese Patterns waren erfolgreich, vermeide diese Fehler"

**Validierung:**
- [ ] Patterns werden nach erfolgreicher Iteration extrahiert
- [ ] Patterns erscheinen im Gemini-Prompt
- [ ] Success-Rate wird aktualisiert
```

### PROMPT 6: Error Logging - Vollständig

```markdown
**Ziel:** Implementiere komplettes error.log nach Spezifikation

**In error_logger.py:**
1. Log-Format:
   ```
   [2024-12-11 16:45:32] ERROR - Iteration {i} Failed
     Command: {cmd}
     Exit Code: {code}
     Stderr: {stderr}
     Stdout: {stdout}
     Duration: {ms}ms
     Retry Attempt: {n}/{max}
     Next Retry: {timestamp}
   
   [2024-12-11 17:15:42] CRITICAL - Max Retries Exceeded
     Command: {cmd}
     Total Attempts: 3
     Last Error: {error}
     Recommendation: {gemini_recommendation}
     Action: Logged, continuing
   ```

2. Integration in action_executor:
   - Bei jedem fehlgeschlagenen Command
   - Vor jedem Retry
   - Bei Max-Retries Exception
   - Gemini-Recommendation abfragen

3. Integration in criteria_evaluator:
   - Bei Kriterium nicht erfüllt
   - Mit Gemini-Analyse warum

**Validierung:**
- [ ] Alle Fehler sind geloggt
- [ ] Format ist lesbar und strukturiert
- [ ] Timestamps sind korrekt
- [ ] Gemini-Recommendations sind vorhanden
```

---

## 🚀 IMPLEMENTIERUNGS-ROADMAP FÜR JULES

```
Week 1 (Days 1-5):
├─ Day 1-3: PROMPT 1 (objective_runner.py Main Loop)
├─ Day 3-4: PROMPT 2 (Gemini Integration)
└─ Day 5: PROMPT 3 (Status.md)

Week 2 (Days 6-10):
├─ Day 6: PROMPT 4 (GitHub Publisher)
├─ Day 7-8: PROMPT 5 (Learning System)
├─ Day 9: PROMPT 6 (Error Logging)
└─ Day 10: Multi-Objective Scheduler

Week 3 (Days 11-15):
├─ Day 11-12: Testing Suite
├─ Day 13: CLI Robustness
├─ Day 14-15: Integration & Bug Fixes
```

---

## ✅ ACCEPTANCE CRITERIA

System ist fertig, wenn:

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
✅ 100% CLI funktional
```

---

**Kontakt für Fragen:** philibertschlutzki@...  
**Spezifikation Referenz:** IMPLEMENTATION_SPEC.md im Repository  
**Status:** Ready for Jules Implementation

---

*Analysiert: 12. Dezember 2025*  
*Version: 1.0*
