# PROMPT FOR JULES: Finalize Gemini Ubuntu CLI Implementation

**Context:**
You are Jules. You are completing the implementation of the `gemini_ubuntu_cli` repository (v2.0).
The repository has been initialized, and the core structure is present, but critical components are missing or incomplete compared to the `IMPLEMENTATION_SPEC.md`.

**Your Goal:**
Ensure the repository is fully production-ready, tested, and compliant with the specification.

---

## 🚨 MISSING ELEMENTS & TASKS

### 1. 🧪 TESTING (Priority: HIGH)
**Current Status:** No tests exist (`collected 0 items`).
**Task:**
- Create a `tests/` directory at the root.
- Implement Unit Tests for:
  - `src/core/objective_parser.py`: Verify parsing of complex markdown, dependencies, and config.
  - `src/core/context_manager.py`: Verify JSON prompt construction.
  - `src/execution/action_executor.py`: Mock dangerous commands and verify they are blocked.
  - `src/shared/models.py`: Verify Pydantic validation.
- Implement Integration Tests for:
  - `src/core/objective_runner.py`: Mock Gemini API and verify the execution loop (Run -> Assess -> Action -> Evaluator).

### 2. 🔄 REFACTORING & CLEANUP
**Current Status:**
- `src/ai/prompt_builder.py` exists but appears legacy/redundant (ContextManager is used).
- `src/execution/criteria_evaluator.py` uses a lazy import for `ActionExecutor`.
**Task:**
- Delete `src/ai/prompt_builder.py` if confirmed unused.
- Refactor `src/execution/criteria_evaluator.py` to accept `ActionExecutor` via dependency injection in `__init__`, avoiding circular imports with `TYPE_CHECKING`.

### 3. 📊 REPORTING ARCHITECTURE
**Current Status:**
- `ObjectiveRunner.update_status_md` duplicates logic that belongs in `MarkdownReporter`.
- `MarkdownReporter` logic is not fully utilized.
**Task:**
- Refactor `src/core/objective_runner.py` to delegate all `status.md` updates to `self.reporter.update_status(...)`.
- Ensure `MarkdownReporter` handles the `execution_result` dictionary correctly (converting if necessary).

### 4. 🔗 INTEGRATION CHECKS
**Current Status:**
- `ObjectiveScheduler` logic relies on `ObjectiveRunner` returning correct status.
- `ContextManager` prompt asks for `next_action` (JSON), matching `ObjectiveRunner` parser. Ensure this alignment persists.
**Task:**
- Verify `src/cli/main.py` correctly passes dependencies to `ObjectiveScheduler`.
- Ensure `src/learning/learnings_store.py` persists data to `learnings/` correctly.

---

## 📝 EXECUTION PLAN FOR JULES

1.  **Initialize Test Suite**: Create `tests/conftest.py` and initial tests. Run `pytest`.
2.  **Refactor Reporter**: Move status logic to `MarkdownReporter`. Verify `ObjectiveRunner` uses it.
3.  **Clean Codebase**: Remove dead code (`prompt_builder.py`). Fix imports.
4.  **Final Verification**: Run `run-all` with a dummy objective (dry-run) to verify the flow.

**Output:**
Submit the changes when all tests pass and the codebase is clean.
