# IMPLEMENTATION SPECIFICATION v2.1 - DETAILLIERTER STATUS
## Gemini Ubuntu CLI - Autonomous Objective Executor

**Version:** 2.1  
**Status:** In Implementierung - Detaillierter Review durchgeführt  
**Last Updated:** Dezember 13, 2025  
**Target Release:** Q1 2025

---

## 📋 EXECUTIVE SUMMARY

Das System wurde von einem **Remote-API-basierten Fernverwaltungstool** zu einem **autonomen, lokal-gesteuerten Zielerfüllungssystem** umgewandelt.

**Aktuelle Implementierungssituation:**
- ✅ Grundstruktur vorhanden (Verzeichnisse, Module, __init__.py)
- ✅ Teilweise Implementierung in core, execution, reporting, ai, learning, shared
- ⚠️ Viele Module sind Skelette oder unvollständig
- ❌ Kritische Funktionalität fehlt oder ist nicht integriert
- ❌ Keine vollständige Closed-Loop-Ausführung

---

## 🔴 HANDLUNGSBEDARF - PRIORITÄTSLISTE

### P0 - KRITISCH (Blockiert Funktionalität)

#### 1. **src/core/objective_parser.py** - TEILWEISE ✅
- Status: Gerüst vorhanden, funktionalität begrenzt
- Fehlende Funktionen:
  - ❌ Fehlerbehandlung für ungültige Markdown
  - ❌ Validierung aller erforderlichen Felder
  - ❌ Support für abhängige Objectives (Dependencies)
  - ❌ Timeout-Parameter richtig extrahieren
  - ❌ Tolerance-Werte korrekt parsen
- Priorität: 🔴 **HOCH** - wird von main.py benötigt

#### 2. **src/core/objective_runner.py** - TEILWEISE ✅
- Status: Grundstruktur vorhanden, Main Loop unvollständig
- Fehlende Funktionen:
  - ❌ Main Execution Loop nicht korrekt implementiert
  - ❌ Iteration-Zaehler und Termination Conditions
  - ❌ Integration mit Gemini API
  - ❌ State Assessment vor jeder Iteration
  - ❌ Kriterium-Bewertung
  - ❌ Retry-Logik mit max 3x
  - ❌ Integration mit GitHub Reporter
  - ❌ Pause/Resume Logik
- Priorität: 🔴 **KRITISCH** - Herz des Systems

#### 3. **src/execution/action_executor.py** - FEHLT ❌
- Status: Nicht implementiert oder nur Skelett
- Anforderungen:
  - ❌ Befehl-Ausführung mit subprocess
  - ❌ Full sudo/root Support
  - ❌ Timeout-Handling (600 Sekunden default)
  - ❌ Output-Capture (stdout, stderr)
  - ❌ Exit-Code Handling
  - ❌ Fehlerbehandlung & Error-Logging
- Priorität: 🔴 **KRITISCH** - notwendig für Ausführung

#### 4. **src/execution/criteria_evaluator.py** - FEHLT ❌
- Status: Nicht implementiert
- Anforderungen:
  - ❌ Gemini-API Call für Kriterium-Bewertung
  - ❌ Shell-Befehle aus Kriterien extrahieren
  - ❌ Befehle ausführen
  - ❌ Outputs vergleichen
  - ❌ Toleranz-Werte berücksichtigen
  - ❌ Boolean Result zurückgeben
- Priorität: 🔴 **KRITISCH** - notwendig für Success-Check

#### 5. **src/ai/gemini_async.py** - TEILWEISE ✅
- Status: Grundstruktur vorhanden, Integration unvollständig
- Fehlende Funktionen:
  - ❌ Async API Calls
  - ❌ Full Context Window Management
  - ❌ Error Handling bei API-Ausfällen
  - ❌ Timeout Handling
  - ❌ Retry-Logik
  - ❌ Token Counting
  - ❌ Cost Tracking
- Priorität: 🔴 **KRITISCH** - KI-Herz des Systems

#### 6. **src/reporting/github_publisher.py** - FEHLT ❌
- Status: Nicht implementiert
- Anforderungen:
  - ❌ 10-Minuten Auto-Push Logic
  - ❌ Git Client Integration
  - ❌ Commit Message Generation
  - ❌ Push zu GitHub
  - ❌ Error Handling bei Netzwerkfehlern
  - ❌ Async Task Management
- Priorität: 🔴 **KRITISCH** - Logging-Backbone

---

### P1 - HOCH (Funktionalität ist beeinträchtigt)

#### 7. **src/reporting/markdown_reporter.py** - FEHLT ❌
- Status: Nicht implementiert
- Anforderungen:
  - ❌ Status.md Live-Updates
  - ❌ Error.log Schreiben
  - ❌ Snapshot Management (before.json, after.json)
  - ❌ Markdown Tabellen generieren
  - ❌ Iteration History formatieren
- Priorität: 🔴 **HOCH** - User-Feedback

#### 8. **src/reporting/dashboard_generator.py** - FEHLT ❌
- Status: Nicht implementiert
- Anforderungen:
  - ❌ Auto-generate dashboard.md
  - ❌ Summary Statistics berechnen
  - ❌ Running Objectives anzeigen
  - ❌ Completed/Failed Listen
  - ❌ Performance Metrics
  - ❌ Alle 10 Minuten updaten
- Priorität: 🔴 **HOCH** - User-Übersicht

#### 9. **src/core/objective_scheduler.py** - TEILWEISE ✅
- Status: Grundstruktur, Dependencies nicht vollständig
- Fehlende Funktionen:
  - ❌ Dependency Resolution
  - ❌ Queue Management
  - ❌ Parallel Execution für unabhängige Objectives
  - ❌ Sequential Execution für abhängige
  - ❌ Error Propagation
  - ❌ Status Tracking
- Priorität: 🟡 **MEDIUM** - nur für run-all Mode

#### 10. **src/learning/learnings_store.py** - FEHLT ❌
- Status: Nicht implementiert
- Anforderungen:
  - ❌ 40GB Speicher Management
  - ❌ Pattern Persistence (JSON)
  - ❌ Success Rate Calculation
  - ❌ Query Interface für Patterns
  - ❌ Add/Update Pattern Methods
- Priorität: 🟡 **HOCH** - für Prompt-Optimierung

#### 11. **src/learning/prompt_optimizer.py** - FEHLT ❌
- Status: Nicht implementiert
- Anforderungen:
  - ❌ Patterns in Prompt integrieren
  - ❌ Failed Approaches warnen
  - ❌ Success Patterns empfehlen
  - ❌ Dynamic Prompt Building
- Priorität: 🟡 **HOCH** - für AI-Optimierung

#### 12. **src/shared/models.py** - TEILWEISE ✅
- Status: Grundmodelle vorhanden, fehlende Models
- Fehlende Pydantic Models:
  - ❌ ActionPlan
  - ❌ ExecutionResult
  - ❌ SystemState
  - ❌ CriteriaResult
  - ❌ IterationResult
  - ❌ DashboardData
  - ❌ LearningPattern
- Priorität: 🟡 **HOCH** - für Type Safety

#### 13. **src/shared/config.py** - TEILWEISE ✅
- Status: Vorhanden, aber möglicherweise unvollständig
- Zu überprüfen:
  - ✅ Alle .env Variablen geladen?
  - ✅ Defaults korrekt?
  - ✅ Validation implementiert?
  - ✅ 40GB Memory Limit richtig?
- Priorität: 🟡 **MEDIUM**

#### 14. **src/shared/github_client.py** - TEILWEISE ✅
- Status: Vorhanden, Integration unklar
- Zu überprüfen/Implementieren:
  - ❌ Async Git Operations
  - ❌ Commit/Push Logik
  - ❌ Error Handling
  - ❌ Authentication
- Priorität: 🟡 **MEDIUM**

---

### P2 - MITTEL (Enhancement)

#### 15. **Tests** - FEHLT ❌
- Status: Keine Unit Tests gefunden
- Anforderungen:
  - ❌ Unit Tests für jeden Core-Modul
  - ❌ Integration Tests
  - ❌ Mock Gemini API
  - ❌ Mock GitHub Integration
  - ❌ Error Scenario Tests
- Priorität: 🟡 **MEDIUM**

#### 16. **Error Handling** - UNVOLLSTÄNDIG ⚠️
- Status: Uneinheitlich implementiert
- Anforderungen:
  - ❌ Custom Exception Classes
  - ❌ Error Recovery Patterns
  - ❌ Graceful Degradation
- Priorität: 🟡 **MEDIUM**

#### 17. **Documentation** - TEILWEISE ✅
- Status: README.md großartig, Code-Docs fehlen
- Anforderungen:
  - ❌ Docstrings in allen Modulen
  - ❌ API Documentation
  - ❌ Integration Guide
  - ❌ Architecture Diagram
- Priorität: 🟢 **LOW**

---

## 📊 IMPLEMENTATION STATUS - MATRIX

| Modul | Status | % Fertig | Blockt | Priority |
|-------|--------|---------|--------|----------|
| objective_parser | ⚠️ Skelett | 40% | runner | 🔴 P0 |
| objective_runner | ⚠️ Skelett | 30% | all | 🔴 P0 |
| action_executor | ❌ Fehlt | 0% | runner | 🔴 P0 |
| criteria_evaluator | ❌ Fehlt | 0% | runner | 🔴 P0 |
| gemini_async | ⚠️ Skelett | 50% | runner | 🔴 P0 |
| github_publisher | ❌ Fehlt | 0% | runner | 🔴 P0 |
| markdown_reporter | ❌ Fehlt | 0% | reporter | 🔴 P1 |
| dashboard_generator | ❌ Fehlt | 0% | reporter | 🔴 P1 |
| objective_scheduler | ⚠️ Skelett | 40% | run-all | 🟡 P1 |
| learnings_store | ❌ Fehlt | 0% | optimizer | 🟡 P1 |
| prompt_optimizer | ❌ Fehlt | 0% | runner | 🟡 P1 |
| models | ⚠️ Skelett | 50% | all | 🟡 P1 |
| config | ⚠️ Vorhanden | 70% | startup | 🟡 P1 |
| logger | ✅ Vorhanden | 80% | startup | 🟡 P1 |
| github_client | ⚠️ Vorhanden | 60% | reporter | 🟡 P1 |
| Tests | ❌ Fehlt | 0% | all | 🟡 P2 |

---

## 🚀 IMPLEMENTATION ROADMAP - TÄGLICHER FORTSCHRITT

### **TAG 1-2: Foundation (P0 Prerequisite)**

**Ziel:** Alle Pydantic Models und Config fertig

```
- [ ] src/shared/models.py COMPLETE
       - ObjectiveSpec vollständig
       - ActionPlan neu
       - ExecutionResult neu
       - SystemState neu
       - CriteriaResult neu
       - IterationResult neu
       - Alle mit vollständiger Dokumentation

- [ ] src/shared/config.py COMPLETE
       - Alle Settings validiert
       - Defaults korrekt
       - Type Hints überall

- [ ] src/shared/logger.py VERIFIED
       - Logging funktioniert
       - Levels OK
```

### **TAG 3: Parser (P0)**

**Ziel:** objective_parser.py funktioniert zu 100%

```
- [ ] Markdown Parsing:
       - Title extrahieren
       - Primary Goal extrahieren
       - Success Criteria parsen (List)
       - Configuration Section parsen (YAML)
       - Dependencies parsen (List)
       - Tags parsen (List)

- [ ] Validierung:
       - Alle erforderlichen Felder present?
       - Types korrekt?
       - Werte sinnvoll?
       - Exception für Fehler

- [ ] ObjectiveSpec zurückgeben
```

### **TAG 4: AI Integration (P0)**

**Ziel:** Gemini API funktioniert

```
- [ ] gemini_async.py COMPLETE
       - async def call_gemini(prompt, context, max_tokens)
       - Error Handling (API Down, Quota Exceeded)
       - Retry Logic (3x mit Backoff)
       - Token Counting
       - Cost Tracking
       - Return: str (response text)

- [ ] Token Manager
       - count_tokens(text)
       - check_budget(tokens, cost_limit)
       - update_usage(tokens, cost)
```

### **TAG 5: Execution (P0)**

**Ziel:** Befehle können ausgeführt werden

```
- [ ] action_executor.py COMPLETE
       - async def execute(cmd: str, timeout: int, sudo: bool)
       - Subprocess mit Timeout
       - Output Capture (stdout, stderr)
       - Exit Code
       - Exception Handling
       - Max 3x Retry bei Fehler

- [ ] criteria_evaluator.py COMPLETE
       - async def evaluate_criteria(spec, system_state)
       - Für jedes Criterion:
         * Extract shell command
         * Execute command
         * Compare result mit target
         * Apply tolerance
         * Return: True/False
```

### **TAG 6-7: Core Loop (P0)**

**Ziel:** objective_runner.py ist funktional

```
- [ ] Main Execution Loop:
       LOOP (iteration 1 to max_iterations):
         1a. state_assessor.get_system_state() → SystemState
         1b. gemini_async.call_gemini(prompt) → ActionPlan
         1c. Parse ActionPlan → List[Command]
         LOOP (each command, max 3x):
             action_executor.execute(cmd) → ExecutionResult
         1d. criteria_evaluator.evaluate_all() → bool success
         1e. markdown_reporter.update_status() → status.md
         1f. IF success: BREAK
         1g. IF iteration >= max_iterations: BREAK

- [ ] Termination Conditions:
       - Success Criteria all met?
       - Max iterations reached?
       - Critical error? (Gemini API Down)
       - User interrupt? (Ctrl+C)

- [ ] Result Assembly:
       - Success: bool
       - Iterations: int
       - Duration: float
       - Final State: SystemState
       - Error: Optional[str]
```

### **TAG 8: Reporting (P1)**

**Ziel:** GitHub Integration funktioniert

```
- [ ] markdown_reporter.py COMPLETE
       - update_status(iteration, current_state)
       - write_error_log(error, command, output)
       - save_snapshot(state, filename)
       - Format: Markdown Tables, Clear Structure

- [ ] github_publisher.py COMPLETE
       - async auto_push_to_github() (10min interval)
       - git add/commit/push
       - Error Handling (Network Down)
       - Async Background Task

- [ ] dashboard_generator.py COMPLETE
       - async auto_generate_dashboard() (10min)
       - Summary Stats
       - Running Objectives List
       - Completed/Failed
       - Performance Metrics
```

### **TAG 9: Multi-Objective (P1)**

**Ziel:** Scheduler funktioniert

```
- [ ] objective_scheduler.py COMPLETE
       - Dependency Resolution (DAG)
       - Queue Management
       - Sequential Execution für abhängige
       - Error Propagation (stopp bei Fehler)
       - Status Tracking

- [ ] run-all Mode
       - Alle .md in objectives/ laden
       - In Reihenfolge nach Dependencies
       - Parallel Execution (für unabhängige)
```

### **TAG 10: Learning (P1)**

**Ziel:** Learning System functional

```
- [ ] learnings_store.py COMPLETE
       - Store successful patterns
       - Store failed approaches
       - Query by context
       - Persistence (JSON files)

- [ ] prompt_optimizer.py COMPLETE
       - Integrate patterns in Prompt
       - Warn failed approaches
       - Recommend success patterns
       - Dynamic Prompt Building
```

### **TAG 11-15: Integration & Testing**

**Ziel:** System End-to-End funktioniert

```
- [ ] Integration Tests
       - Single Objective End-to-End
       - Multi-Objective mit Dependencies
       - Error Recovery
       - GitHub Integration

- [ ] Mock Tests
       - Mock Gemini API
       - Mock Git Operations
       - Mock System Commands

- [ ] Error Scenario Tests
       - Gemini API Down
       - GitHub Auth Failed
       - Command Timeout
       - Invalid Objective File

- [ ] Documentation
       - Docstrings in allen Modulen
       - API Documentation
       - Architecture Diagram
       - Usage Examples
```

---

## 📝 DETAILLIERTE MODULE-SPEZIFIKATION

### 1. src/core/objective_parser.py - ERWARTET

**Aktuelle Situation:** ~40% implementiert

**Zu implementieren:**

```python
class ObjectiveParser:
    def parse(self, file_path: Path) -> ObjectiveSpec:
        """
        Parse Markdown file → ObjectiveSpec
        
        Struktur:
        # Objective: <title>
        ## Primary Goal
        <goal text>
        
        ## Success Criteria
        - <criterion1>
        - <criterion2>
        ...
        
        ## Configuration
        max_iterations: <int>
        max_tokens: <int>
        command_timeout: <int>
        ...
        
        ## Dependencies
        depends_on: [<obj1>, <obj2>]
        
        ## Tags
        tags: [<tag1>, <tag2>]
        """
        
        # 1. Read file
        content = file_path.read_text()
        
        # 2. Extract sections using Regex
        title = extract_title(content)
        goal = extract_section(content, "## Primary Goal")
        criteria = extract_list(content, "## Success Criteria")
        config = extract_yaml(content, "## Configuration")
        deps = extract_list(content, "## Dependencies")
        tags = extract_list(content, "## Tags")
        
        # 3. Validate all required fields present
        if not title: raise ValueError("Missing title")
        if not goal: raise ValueError("Missing Primary Goal")
        if not criteria: raise ValueError("Missing Success Criteria")
        
        # 4. Parse Configuration (YAML subset)
        config_dict = parse_yaml_subset(config)
        
        # 5. Create ObjectiveSpec
        return ObjectiveSpec(
            title=title,
            primary_goal=goal,
            success_criteria=criteria,
            max_iterations=config_dict.get('max_iterations', 5),
            max_tokens=config_dict.get('max_tokens', 100000),
            command_timeout=config_dict.get('command_timeout', 300),
            tolerance=config_dict.get('tolerance', '5%'),
            log_level=config_dict.get('log_level', 'INFO'),
            dependencies=deps,
            tags=tags,
        )
```

**Tests erforderlich:**
- Valid Markdown file → ObjectiveSpec ✅
- Invalid/Missing fields → ValueError ✅
- YAML parsing korrekt ✅
- Dependencies list korrekt ✅

---

### 2. src/core/objective_runner.py - ERWARTET

**Aktuelle Situation:** ~30% implementiert (Skelett)

**Zu implementieren - Main Loop:**

```python
class ObjectiveRunner:
    async def run(self) -> dict:
        """
        Main Execution Loop:
        
        LOOP iteration 1..max_iterations:
            1. ASSESS: System State sammeln
            2. BUILD: Gemini Prompt mit Context
            3. CALL: Gemini API
            4. PARSE: Action Plan extrahieren
            5. EXECUTE: Befehle ausführen (retry 3x)
            6. EVALUATE: Success Criteria prüfen
            7. LOG: Status aktualisieren
            8. PUSH: GitHub update (async)
            IF all criteria met: break
            IF iteration >= max_iterations: break
        
        Return: {
            'success': bool,
            'iterations': int,
            'duration': float (seconds),
            'final_state': SystemState,
            'error': Optional[str]
        }
        """
        
        start_time = time.time()
        iteration_count = 0
        
        for iteration in range(1, self.objective_spec.max_iterations + 1):
            iteration_count = iteration
            logger.info(f"Iteration {iteration}/{self.objective_spec.max_iterations}")
            
            # 1. ASSESS
            current_state = await self.state_assessor.assess()
            
            # 2. BUILD PROMPT
            learnings = await self.learnings_store.get_patterns()
            prompt = self.prompt_builder.build(
                objective=self.objective_spec,
                current_state=current_state,
                learnings=learnings,
                iteration=iteration
            )
            
            # 3. CALL GEMINI
            try:
                response = await self.gemini_client.call_gemini(
                    prompt=prompt,
                    max_tokens=self.objective_spec.max_tokens
                )
            except Exception as e:
                logger.error(f"Gemini API Error: {e}")
                return {
                    'success': False,
                    'iterations': iteration_count,
                    'duration': time.time() - start_time,
                    'error': str(e)
                }
            
            # 4. PARSE ACTION PLAN
            try:
                action_plan = self.action_parser.parse(response)
            except Exception as e:
                logger.error(f"Failed to parse action plan: {e}")
                continue
            
            # 5. EXECUTE
            for i, action in enumerate(action_plan.actions):
                retries = 0
                max_retries = 3
                
                while retries < max_retries:
                    try:
                        result = await self.action_executor.execute(
                            command=action.command,
                            timeout=self.objective_spec.command_timeout,
                            sudo=action.sudo
                        )
                        
                        if result.success:
                            break
                        else:
                            retries += 1
                            if retries < max_retries:
                                await asyncio.sleep(5)  # Wait before retry
                    except Exception as e:
                        logger.error(f"Execution error: {e}")
                        retries += 1
            
            # 6. EVALUATE CRITERIA
            criteria_results = await self.criteria_evaluator.evaluate_all(
                spec=self.objective_spec,
                current_state=current_state
            )
            
            all_met = all(criteria_results)
            
            # 7. LOG
            await self.markdown_reporter.update_status(
                iteration=iteration,
                criteria_results=criteria_results,
                action_plan=action_plan,
                current_state=current_state
            )
            
            # 8. PUSH (async)
            asyncio.create_task(self.github_publisher.push_update())
            
            # CHECK SUCCESS
            if all_met:
                logger.info("✅ All success criteria met!")
                return {
                    'success': True,
                    'iterations': iteration_count,
                    'duration': time.time() - start_time,
                    'final_state': current_state
                }
        
        # Max iterations reached
        logger.warning(f"⚠️  Max iterations ({iteration_count}) reached")
        return {
            'success': False,
            'iterations': iteration_count,
            'duration': time.time() - start_time,
            'error': 'Max iterations reached without meeting all criteria'
        }
```

---

### 3. src/execution/action_executor.py - FEHLT ❌

**Zu implementieren:**

```python
class ActionExecutor:
    async def execute(self, command: str, timeout: int, sudo: bool = False) -> ExecutionResult:
        """
        Execute shell command with timeout
        
        Args:
            command: Shell command string (e.g., "apt update")
            timeout: Timeout in seconds
            sudo: True = execute with sudo
            
        Returns:
            ExecutionResult:
                success: bool
                exit_code: int
                stdout: str
                stderr: str
                duration: float (ms)
                
        Raises:
            TimeoutError: if command exceeds timeout
            ExecutionError: if command fails
        """
        
        # Prepend sudo if requested
        if sudo:
            full_command = f"sudo {command}"
        else:
            full_command = command
        
        start_time = time.time()
        
        try:
            process = await asyncio.create_subprocess_shell(
                full_command,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            
            stdout, stderr = await asyncio.wait_for(
                process.communicate(),
                timeout=timeout
            )
            
            duration = (time.time() - start_time) * 1000  # ms
            exit_code = process.returncode
            
            return ExecutionResult(
                success=exit_code == 0,
                exit_code=exit_code,
                stdout=stdout.decode('utf-8', errors='ignore'),
                stderr=stderr.decode('utf-8', errors='ignore'),
                duration=duration
            )
            
        except asyncio.TimeoutError:
            logger.error(f"Command timeout: {command}")
            raise TimeoutError(f"Command exceeded {timeout}s timeout")
        except Exception as e:
            logger.error(f"Execution error: {e}")
            raise ExecutionError(str(e))
```

---

### 4. src/execution/criteria_evaluator.py - FEHLT ❌

**Zu implementieren:**

```python
class CriteriaEvaluator:
    async def evaluate_all(self, spec: ObjectiveSpec, current_state: SystemState) -> List[bool]:
        """
        Evaluate all success criteria
        
        For each criterion:
            1. Extract shell command (e.g., "which htop")
            2. Execute command
            3. Compare result with expected output
            4. Apply tolerance
            5. Ask Gemini for semantic evaluation
            
        Returns:
            List[bool]: True if criterion met, False otherwise
        """
        
        results = []
        
        for criterion in spec.success_criteria:
            try:
                # 1. Extract shell command from criterion
                command = self._extract_command(criterion)
                
                # 2. Execute
                exec_result = await self.action_executor.execute(
                    command=command,
                    timeout=60,
                    sudo=False
                )
                
                # 3. Evaluate semantically via Gemini
                evaluation = await self.gemini_client.call_gemini(
                    prompt=f"""
                    Criterion: {criterion}
                    Command: {command}
                    Exit Code: {exec_result.exit_code}
                    Output: {exec_result.stdout}
                    Error: {exec_result.stderr}
                    
                    Is this criterion met? Answer only 'YES' or 'NO'.
                    """,
                    max_tokens=10
                )
                
                criterion_met = 'YES' in evaluation.upper()
                results.append(criterion_met)
                
            except Exception as e:
                logger.error(f"Criterion evaluation error: {e}")
                results.append(False)
        
        return results
```

---

## 🔧 DETAILLIERTE KONFIGURATION

### .env ERFORDERLICHE VARIABLEN

```bash
# GitHub Integration
GITHUB_TOKEN=ghp_xxxxxxxxxx                    # GitHub PAT
GITHUB_REPO=owner/repo-name                    # Repository für Logs
GITHUB_BRANCH=main                             # Branch zum Push
AUTO_COMMIT_INTERVAL_MINUTES=10                # Push interval

# Gemini API
GEMINI_API_KEY=AIzaSy_xxxxxxxxxx              # Google API Key
GEMINI_MODEL=gemini-2.5-flash                  # Modell (2.5 empfohlen)
GEMINI_COST_LIMIT_USD=100                      # Max Budget
GEMINI_MAX_TOKENS_PER_REQUEST=100000           # Token limit

# System
MEMORY_LIMIT_GB=40                             # Speicher für Learnings
LOG_DIRECTORY=./logs
SNAPSHOT_DIRECTORY=./snapshots
RUNS_DIRECTORY=./runs

# Execution
SYSTEM_USER=ubuntu                             # Benutzer für Befehle
SUDO_ENABLED=true                              # Sudo erlaubt?
ROOT_ENABLED=true                              # Root erlaubt?

# Logging
LOG_LEVEL=INFO                                 # DEBUG, INFO, ERROR
```

---

## 📊 GITHUB REPOSITORY STRUKTUR

```
gemini-agent-logs/
├── README.md                              # Übersicht
├── dashboard.md                           # Live Dashboard (auto-gen)
├── audit.log                              # Git Audit Trail
├── runs/
│   ├── run_001_2025-12-13_10-30/
│   │   ├── status.md                      # Live Status (aktualisiert 10min)
│   │   ├── error.log                      # Fehler detailliert
│   │   ├── execution_log.md               # Alle Befehle
│   │   └── snapshots/
│   │       ├── before.json                # System State vorher
│   │       └── after.json                 # System State nachher
│   └── run_002_2025-12-13_11-00/
├── learnings/
│   ├── successful_patterns.json           # Erfolgreiche Patterns
│   ├── failed_approaches.json             # Fehlerhafte Ansätze
│   └── objective_history.json             # History
└── objectives/                            # User schreibt hier
    ├── nginx_optimization.md
    ├── database_upgrade.md
    └── README.md
```

---

## 🧪 TESTING ERFORDERLICH

### Unit Tests (Priority: P2)

```python
# tests/test_objective_parser.py
test_parse_valid_objective()
test_parse_missing_title()
test_parse_malformed_yaml()

# tests/test_action_executor.py
test_execute_valid_command()
test_execute_with_timeout()
test_execute_with_sudo()
test_execute_with_error()

# tests/test_criteria_evaluator.py
test_evaluate_criterion_success()
test_evaluate_criterion_failure()
test_evaluate_with_tolerance()

# tests/test_gemini_async.py
test_call_gemini_success()
test_call_gemini_api_error()
test_call_gemini_retry_logic()

# tests/test_github_publisher.py
test_push_to_github()
test_push_auth_error()
test_auto_push_interval()
```

### Integration Tests (Priority: P2)

```python
# tests/test_objective_runner.py
test_single_objective_success()
test_single_objective_max_iterations()
test_objective_with_dependencies()
test_objective_with_error_recovery()

# tests/test_scheduler.py
test_run_all_objectives()
test_dependency_resolution()
test_parallel_execution()
```

---

## ✅ SUCCESS CRITERIA - MVP READY

Das System ist **produktionsbereit**, wenn:

- [ ] ✅ Objectives in Markdown definierbar
- [ ] ✅ Closed-Loop läuft 15 Iterationen
- [ ] ✅ Status.md aktualisiert sich live (10min Push)
- [ ] ✅ Gemini-Kontext über alle Iterationen persistiert
- [ ] ✅ GitHub Dashboard funktioniert
- [ ] ✅ Fehlerbehandlung & Logging robust
- [ ] ✅ Performance-Metriken erfasst
- [ ] ✅ Learnings gespeichert & wiederverwendet
- [ ] ✅ Multi-Objective mit Dependencies
- [ ] ✅ Alle Unit Tests grün
- [ ] ✅ Alle Integration Tests grün
- [ ] ✅ Error Scenario Tests bestanden
- [ ] ✅ README.md vollständig (s.o.)
- [ ] ✅ Docstrings in allen Modulen

---

## 📞 NÄCHSTE SCHRITTE

1. **Diese Spezifikation überprüfen** → TAGs für "FEHLT" vs "Skelett" vs "Vorhanden"
2. **TAG 1-2: Alle Models & Config** → Pydantic Complete
3. **TAG 3-5: P0 Module** → objective_parser, action_executor, criteria_evaluator, gemini_async
4. **TAG 6-7: objective_runner** → Main Loop
5. **TAG 8-10: Integration** → Reporter, Scheduler, Learning
6. **TAG 11-15: Testing & Polish** → Tests, Docs, Errorhandling

---

**Status:** 🔴 **READY FOR IMPLEMENTATION**  
**Prepared by:** Detaillierter Repository Review  
**Date:** Dezember 13, 2025

*Next Update: Nach Implementation Phase 1*