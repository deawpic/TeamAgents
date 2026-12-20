---
name: systematic-debugging
description: >-
  Evidence-first root-cause debugging across 4 phases (investigate, compare patterns, test single hypothesis, single root-cause fix) aligned with TeamAgents Zero-Test and Max-2-Attempts rules.
---

# Systematic Debugging Skill

Random fixes waste tokens and introduce regressions.

```text
IRON LAW: NO FIXES WITHOUT ROOT CAUSE INVESTIGATION FIRST
```

---

## ⚡ Token & Test Control Alignment
- **Default Mode (Zero-Test Policy)**: Investigate using full error messages, stack traces, static checks (`tsc --noEmit`, `mypy --quick`, `ruff check`, `py_compile`), `git diff`, and read-only diagnostics. Do **not** create or execute unit tests unless Testing Mode is explicitly requested.
- **Testing Mode (Opt-In Only)**: When explicitly asked to write/run tests, create a minimal single-target reproduction and use log-suppression flags (`pytest <path> -q --tb=short --maxfail=1`, `npx vitest run <path> --reporter=compact`).

---

## The Four Phases

Complete each phase before moving to the next.

### Phase 1: Root Cause Investigation
1. **Read errors completely**: Never skim stack traces; record exact line numbers, file paths, and error codes.
2. **Confirm exact trigger**: Capture minimal reproducible steps/inputs; if intermittent, collect more evidence instead of guessing.
3. **Check recent changes**: Inspect `git diff`, recent commits, dependency/config changes, and environment drift.
4. **Isolate multi-component boundaries**: At each layer (API → service → DB, or build → runtime), inspect field names, types, statuses, and config presence—always **redact secrets** before logging.
5. **Trace data flow backward**: Follow the bad value upstream from symptom to origin and fix at the source, not the symptom.

### Phase 2: Pattern Analysis
1. Locate working code performing a similar task in the same codebase.
2. Read the working reference completely (do not skim).
3. List every difference between working and failing paths, however small.
4. Check hidden assumptions, dependencies, and config invariants.

### Phase 3: Single Hypothesis & Minimal Check
1. State one falsifiable hypothesis explicitly: `"X is the root cause because Y."`
2. Change **one variable at a time** with the smallest diagnostic or fix possible.
3. Verify the result before stacking additional changes.
4. If uncertain, state what is unknown and inspect further instead of guessing.

### Phase 4: Single Root-Cause Fix & Circuit Breaker
1. Implement **one** targeted fix addressing the verified root cause—no bundled refactoring or `"while I'm here"` edits.
2. Verify deterministically (static checks exit code `0`, and original symptom check if in scope).
3. **Strict Max-2-Attempt Circuit Breaker**:
   - **Attempt 1 fails**: Re-enter Phase 1 with the new evidence.
   - **Attempt 2 fails**: **STOP IMMEDIATELY.** Revert broken changes, question underlying assumptions/architecture, and report the concise error signature (<5 lines) to the user. **Never attempt Fix #3 blindly.**

---

## Red Flags — STOP and Return to Phase 1
- `"Quick fix for now, investigate later"`
- `"Let me change X, Y, and Z at once and see what sticks"`
- `"It's probably X"` (without tracing data flow)
- Catching and swallowing exceptions to silence symptoms
- Each fix reveals a new symptom elsewhere (signals an architectural/coupling flaw)
