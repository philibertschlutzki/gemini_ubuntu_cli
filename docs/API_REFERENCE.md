# API Referenz

Diese Datei dokumentiert die programmatische Schnittstelle für Entwickler.

## ⚠️ Hinweis

Diese Dokumentation richtet sich an **Entwickler**, die das Tool erweitern oder integrieren möchten.

## Inhaltsverzeichnis

1. [Architektur](#architektur)
2. [Kern-Module](#kern-module)
3. [Klassend okumente](#klassen-dokumentation)
4. [Beispiel-Nutzung](#beispiel-nutzung)
5. [Erweiterung](#erweiterung)

---

## Architektur

### High-Level Überblick

```
CLI (src/cli/)
  └── main.py
        └── [Objective laden]
        └── Core Agent (src/core/)
             └── agent.py
                  └── [Evaluation]
                  └── AI Module (src/ai/)
                  │    └── gemini_interface.py
                  │         └── [Plan generieren]
                  │
                  └── [Execution]
                  │    └─═ Execution Module (src/execution/)
                  │         └── command_executor.py
                  │              └── [Befehl ausführen]
                  │
                  └── [Assessment]
                       └── [Success-Kriterien prüfen]
                       └── [Ergebnis speichern]
                            └─═ Reporting Module (src/reporting/)
                                 └── [GitHub Push]
                                 └── [Dashboard Update]
```

---

## Kern-Module

### 1. `src/cli/main.py`

**Verantwortung:** Befehlszeilenschnittstelle

```python
# Entry point für das CLI
# Nutzer startet: python -m src.cli.main <objective_file>

def main():
    """Hauptfunktion der CLI"""
    pass

def load_objective(path: str) -> Objective:
    """Lädt eine Objective aus Markdown-Datei"""
    pass

def run_single(objective_file: str):
    """Führt ein einzelnes Objective aus"""
    pass

def run_all(objectives_dir: str):
    """Führt alle Objectives nacheinander aus"""
    pass
```

### 2. `src/core/agent.py`

**Verantwortung:** Agentenlogik (Schleife)

```python
class Agent:
    """Autonomer Agent mit Evaluierungs-Planungs-Ausführungs-Schleife"""
    
    def __init__(self, objective: Objective):
        self.objective = objective
        self.current_iteration = 0
        self.max_iterations = objective.max_iterations
    
    async def run(self) -> AgentResult:
        """Führt die Agent-Schleife aus"""
        while self.current_iteration < self.max_iterations:
            self.current_iteration += 1
            
            # Phase 1: Evaluate
            current_state = await self.evaluate()
            
            # Phase 2: Plan
            plan = await self.plan(current_state)
            
            # Phase 3: Execute
            results = await self.execute(plan)
            
            # Phase 4: Assess
            success = await self.assess(results)
            
            if success:
                return AgentResult.SUCCESS
        
        return AgentResult.MAX_ITERATIONS_REACHED
    
    async def evaluate(self) -> SystemState:
        """Bewertet den aktuellen Systemzustand"""
        pass
    
    async def plan(self, current_state: SystemState) -> Plan:
        """Plant die nächsten Aktionen basierend auf KI"""
        pass
    
    async def execute(self, plan: Plan) -> ExecutionResult:
        """Führt den Plan aus"""
        pass
    
    async def assess(self, results: ExecutionResult) -> bool:
        """Bewertet, ob Success Criteria erfüllt sind"""
        pass
```

### 3. `src/ai/gemini_interface.py`

**Verantwortung:** Kommunikation mit Gemini API

```python
class GeminiInterface:
    """Schnittstelle zur Google Gemini API"""
    
    def __init__(self, api_key: str, model: str = "gemini-2.5-flash"):
        self.api_key = api_key
        self.model = model
    
    async def generate_plan(self, prompt: str) -> str:
        """Generiert einen Plan basierend auf einem Prompt"""
        # Request an Gemini API
        response = await self._request(prompt)
        return response.text
    
    async def assess_success(self, criteria: List[str], outputs: List[str]) -> bool:
        """Bewertet, ob Success Criteria erfüllt sind"""
        pass
    
    async def _request(self, prompt: str) -> Response:
        """Interne Methode für API-Requests"""
        pass
```

### 4. `src/execution/command_executor.py`

**Verantwortung:** Ausführen von Linux-Befehlen

```python
class CommandExecutor:
    """Führt Linux-Befehle aus"""
    
    async def execute(self, command: str, timeout: int = 600) -> CommandResult:
        """Führt einen Befehl aus und gibt Ergebnis zurück"""
        try:
            output = subprocess.run(
                command,
                shell=True,
                timeout=timeout,
                capture_output=True,
                text=True
            )
            return CommandResult(
                command=command,
                return_code=output.returncode,
                stdout=output.stdout,
                stderr=output.stderr,
                success=output.returncode == 0
            )
        except subprocess.TimeoutExpired:
            return CommandResult(
                command=command,
                return_code=-1,
                stdout="",
                stderr=f"Command timed out after {timeout}s",
                success=False
            )
    
    async def verify_criterion(self, criterion: str) -> bool:
        """Verifiziert ein Success Criterion durch shell-Befehl"""
        result = await self.execute(criterion)
        return result.success
```

### 5. `src/reporting/github_reporter.py`

**Verantwortung:** Logging und GitHub Integration

```python
class GitHubReporter:
    """Erstellt Logs und pusht zu GitHub"""
    
    def __init__(self, token: str, repo: str, branch: str = "main"):
        self.token = token
        self.repo = repo
        self.branch = branch
    
    async def log_iteration(self, iteration: int, data: IterationData):
        """Protokolliert eine Iteration"""
        pass
    
    async def update_dashboard(self, status: DashboardStatus):
        """Aktualisiert das Dashboard"""
        pass
    
    async def push_to_github(self):
        """Pusht alle Änderungen zu GitHub"""
        pass
```

---

## Klassen-Dokumentation

### `Objective` (src/shared/models.py)

```python
class Objective:
    """Repräsentiert ein Ziel für den Agenten"""
    
    name: str                    # z.B. "install-htop"
    primary_goal: str           # Hauptziel als Text
    success_criteria: List[str] # Liste von Erfolgskriterien
    config: ObjectiveConfig     # Konfiguration (iterations, timeout)
    dependencies: List[str]     # Abhängige Objectives
    tags: List[str]             # Schlagwörter
    
    @classmethod
    def from_markdown(cls, file_path: str) -> "Objective":
        """Lädt Objective aus Markdown-Datei"""
        pass
```

### `SystemState` (src/shared/models.py)

```python
class SystemState:
    """Repräsentiert den aktuellen Systemzustand"""
    
    timestamp: datetime         # Wann wurde das snapshot genommen
    os_info: str               # OS (z.B. "Ubuntu 22.04")
    installed_packages: List[str]  # Installierte Pakete
    running_services: List[str]    # Laufende Services
    disk_usage: Dict[str, float]   # Speichernutzung
    memory_usage: float         # RAM-Nutzung in %
    
    async def capture(cls) -> "SystemState":
        """Erfasst aktuellen Systemzustand"""
        pass
```

### `CommandResult` (src/execution/models.py)

```python
class CommandResult:
    """Ergebnis der Befehlsausfühung"""
    
    command: str                # Der ausgeführte Befehl
    return_code: int           # Exit Code (0 = erfolg)
    stdout: str                # Standardausgabe
    stderr: str                # Fehlersausgabe
    success: bool              # Zusammenfassung: erfolgreich?
    duration: float            # Dauer in Sekunden
```

---

## Beispiel-Nutzung

### Beispiel 1: Eigener Agent

```python
from src.core.agent import Agent
from src.shared.models import Objective

# Laden Sie ein Objective
objective = Objective.from_markdown('objectives/test.md')

# Erstellen Sie einen Agenten
agent = Agent(objective)

# Führen Sie den Agenten aus
result = await agent.run()

if result == AgentResult.SUCCESS:
    print("Objective erfolgreich!")
else:
    print(f"Objective fehlgeschlagen: {result}")
```

### Beispiel 2: Befehl manuell ausführen

```python
from src.execution.command_executor import CommandExecutor

executor = CommandExecutor()

# Befehl ausführen
result = await executor.execute('apt update')

print(f"Return Code: {result.return_code}")
print(f"Output: {result.stdout}")
print(f"Fehler: {result.stderr}")
print(f"Erfolgreich: {result.success}")
```

### Beispiel 3: Gemini API direkt nutzen

```python
from src.ai.gemini_interface import GeminiInterface

gemini = GeminiInterface(api_key="YOUR_API_KEY")

# Einen Plan generieren
prompt = """
Ich möchte htop installieren. Hier ist der aktuelle Systemzustand: ...
Welche Befehle sollte ich ausführen?
"""

plan = await gemini.generate_plan(prompt)
print(plan)
```

---

## Erweiterung

### Neue Execution-Methode hinzufügen

Wenn Sie eine neue Art von Befehl-Ausführung unterstützen möchten (z.B. Docker):

1. Erstellen Sie `src/execution/docker_executor.py`:
   ```python
   from src.execution.command_executor import CommandExecutor
   
   class DockerExecutor(CommandExecutor):
       """Executor für Docker-Container"""
       
       async def execute_in_container(self, image: str, command: str):
           """Führt Befehl in Docker-Container aus"""
           pass
   ```

2. Registrieren Sie es in `src/core/agent.py`

### Neues Reporting-Modul

Wenn Sie zu einem anderen Service als GitHub reporten möchten (z.B. Slack):

1. Erstellen Sie `src/reporting/slack_reporter.py`:
   ```python
   from src.reporting.base_reporter import BaseReporter
   
   class SlackReporter(BaseReporter):
       async def log_iteration(self, iteration, data):
           # Sende zu Slack
           pass
   ```

2. Nutzen Sie es parallel zu GitHub Reporter

---

## Testing

### Unit Tests schreiben

```bash
# Tests laufen
pytest tests/

# Mit Coverage
pytest --cov=src tests/
```

### Beispiel Test

```python
# tests/test_command_executor.py
import pytest
from src.execution.command_executor import CommandExecutor

@pytest.mark.asyncio
async def test_simple_command():
    executor = CommandExecutor()
    result = await executor.execute('echo "hello"')
    
    assert result.success
    assert "hello" in result.stdout
    assert result.return_code == 0
```

---

## Weitere Ressourcen

- **Pydantic Docs:** [pydantic.dev](https://docs.pydantic.dev/)
- **AsyncIO Docs:** [docs.python.org/asyncio](https://docs.python.org/3/library/asyncio.html)
- **Gemini API:** [ai.google.dev](https://ai.google.dev/)
- **GitHub API:** [docs.github.com/rest](https://docs.github.com/en/rest)

---

**Letzte Aktualisierung:** Dezember 2025

🤗 Fragen? Erstelle einen [GitHub Issue](https://github.com/philibertschlutzki/gemini_ubuntu_cli/issues) oder schaue dir die bestehenden Tests an für praktische Beispiele.
