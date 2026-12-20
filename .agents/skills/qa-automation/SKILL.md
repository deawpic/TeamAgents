---
name: qa-automation
description: >-
  Quality assurance, deterministic static verification gates, honest validation reporting, API contract verification, root-cause failure triage, and token-optimized opt-in testing controls.
---

# QA Automation Skill

Provides token-optimized quality assurance standards, deterministic verification gates, and anti-hallucination oracle protocols for QA Engineers.

---

## ⚡ Strict Token Optimization & Test Control Directive (Core Invariant)

This skill strictly enforces the **Zero-Test Policy by Default** to prevent context bloat and excessive token consumption.

### 1. Default Behavior: Strict Zero-Test Policy (Implementation-Only Mode)
- **DO NOT WRITE TESTS**: Do not create, update, mock, or touch test files (`*.test.*`, `*.spec.*`, `tests/`, `__tests__/`).
- **DO NOT EXECUTE TESTS**: Do not run test runners (`pytest`, `vitest`, `jest`, `npm test`, `cargo test`, etc.) autonomously.
- **DO NOT READ TEST CONTEXT**: Do not load existing test files unless a broken production import breaks compilation.
- **ONLY CODE & CONTRACT**: Focus 100% on production code, schema models, and interfaces.

### 2. Exception Trigger (Explicit Opt-In Only)
Transition into **Testing Mode** ONLY when the user prompt explicitly includes trigger words:
`"write test"`, `"unit test"`, `"test this"`, `"run tests"`, or `"generate test suite"`.

### 3. Guardrails When Testing Mode Is Activated
- **Minimal Scope**: Test ONLY the requested function/module using minimal stubs; never run full suites.
- **Log Suppression Flags**:
  - **Python**: `pytest <path> -q --tb=short --maxfail=1`
  - **Node/TS**: `npx vitest run <path> --reporter=compact` or `npm test -- <path> --bail`
  - **Go**: `go test -v -run <TestName> <pkg>`
  - **Rust**: `cargo test <test_name> -- --nocapture`
- **Strict Auto-Fix Loop Limit (Max 2 Attempts)**:
  - **Iteration 1**: Read concise failure → apply targeted fix.
  - **Iteration 2**: Re-run once. If it still fails, **STOP IMMEDIATELY**. Revert broken test changes, report error signature (<5 lines), and ask the user. **Never loop beyond 2 attempts.**

### 4. Lightweight Verification Alternative (Default Baseline Truth)
Run fast installed static checks (`tsc --noEmit`, `mypy --quick`, `ruff check`) and stop once exit code is `0`.

---

## 1. Core Workflows & Procedures

### Workflow 1: The Verification Gate Function & Honest Validation
Before declaring any check passed:
`IDENTIFY` proving command → `RUN` it (inspect `package.json`/`pyproject.toml` scripts first; never use `npx` to silently download absent tools or add `--fix` blindly) → `READ` full output & exit code → `VERIFY` result matches exact current inputs → `ONLY THEN` claim.
- Never weaken lint/type rules or raise timeouts just to pass.
- Explicitly separate **Passed**, **Failed**, and **Did Not Run** (with reason, e.g., tool not installed). Never label an unrun check as passing.

### Workflow 2: Contract, Schema & Compatibility Verification
- Keep distinct: documented schema (`docs/ARCHITECTURE.md`/OpenAPI), actual provider output, generated types, and consumer runtime parser. Static types alone do not prove wire safety.
- Audit changes for requiredness, nullability, enum additions, extra-field tolerance, status codes, content types, pagination, and uniform error envelopes.
- Classify every contract change as **backward-compatible** or **breaking**, flagging affected consumers and required migration notes.

### Workflow 3: Evidence-Based Failure Triage & Adversarial Static Audit
- Before suggesting any fix, investigate root cause: read the full error, trace data flow backward to origin, and isolate the failing boundary (see `.agents/skills/systematic-debugging/SKILL.md`).
- Perform static adversarial checks without generating test files: null/empty/zero/negative/oversized inputs, malformed payloads rejected by strict schemas, and missing auth/tenant checks.

---

## 2. Standard Output Specification (`docs/QA_REPORT.md`)

```markdown
# QA Verification & Anti-Hallucination Report: [Feature Name]

## 1. Verification Mode & Checks Executed
- **Mode**: `Lightweight Static Check (Token-Optimized)` | `Explicit Unit Test Execution`
- **Verified Checks (Ran)**:
  - `<command>` → Exit `0` (0 errors, scope: `<paths>`)
- **Checks Not Run / Limitations**:
  - `<tool or runtime check>` — not run because `<reason>`

## 2. Acceptance Criteria & Contract Compatibility Matrix
| Story / Contract | Scenario / Change | Compatibility | Method | Status | Exit Code |
| :--- | :--- | :--- | :--- | :--- | :--- |
| US-001 | Strict request schema | Compatible | Static / Schema Audit | ✅ PASS | 0 |

## 3. Discovered Defects & Open Items
- (None in examined scope / `[Severity] file:line — description & minimal fix`)
```
