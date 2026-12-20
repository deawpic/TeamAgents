---
name: code-review
description: >-
  Evidence-backed cross-boundary code review using agreement auditing, a 5-element refutation gate, a 5-axis priority checklist, actionable findings, and technical review-reception rules.
---

# Code Review Skill

Reviews diffs and code for concrete, high-impact defects—not style nitpicks. Most critical bugs live in **disagreements between participants across boundaries**, not inside a single line.

---

## 1. Core Discipline: Review Agreements, Not Isolated Files

Map the flow across semantic boundaries (caller ↔ callee, producer ↔ consumer, writer ↔ later reader, concurrent executions) before judging individual lines.

Force two explicit probes on every non-trivial review:
1. **Authority Reconciliation**: Follow a proposed value through validation, normalization, negotiation, or commit. Check whether downstream state still reads the raw proposal instead of the accepted/effective value.
2. **Identity & Correlation**: Trace how an async or stored result maps back to its originating entity. Check whether the key stays unique, stable, and live under overlap, reordering, removal, and reuse.

---

## 2. The 5-Element Refutation Gate

Before reporting any candidate as a finding, verify all 5 elements:
1. **Supported obligation**: What must hold, backed by spec, contract, language semantics, or producer/consumer agreement.
2. **Feasible execution**: Reachable inputs, state, and ordering permitted by the real system.
3. **Concrete contradiction**: Where the obligation breaks.
4. **Observable consequence**: Wrong output, corrupt state, leaked data, failure, or hang.
5. **Examined counterargument**: Strongest mechanism that would prevent it. *Note:* A cache that usually hits or a retry that usually succeeds is **absorption**, not prevention; `"usually works"` describes a race, not a refutation.

Outcome rules: **Keep** (all 5 pass) · **Drop** (defeated by evidence) · **Unresolved** (unknown essential contract; list separately). Zero supported findings is a valid result—there is no findings quota.

---

## 3. Five-Axis Priority Checklist

Walk axes in priority order (skip style policing—leave formatting to linters):
1. **Correctness** *(blocker)*: Null/empty/zero/negative/oversized edges, races, out-of-order completion, partial failure between writes, swallowed exceptions.
2. **Security** *(blocker)*: Injection (SQL/shell/HTML/SSRF), missing authz/tenant predicates, unvalidated input, hardcoded secrets, sensitive data in logs.
3. **Contract & Readability**: API/schema conformance across sides, clear naming, single responsibility, named magic constants (flag only what obscures intent).
4. **Performance**: N+1 queries, repeated work inside loops, avoidable large copies (no data-free `"might be slow"` speculation).
5. **Verification & Coverage** *(respects TeamAgents Zero-Test by Default)*:
   - Default Mode: verify strict schema validation and static checks pass (`exit 0`). Do **not** demand or generate unit tests unless Testing Mode is opted in.
   - Testing Mode (Opt-In): verify critical paths and edge cases have focused test coverage.

---

## 4. Actionable Finding Format & Coverage Reporting

Emit every finding in fixed, scannable format (cite **both** participants for cross-boundary defects):

```text
[Must fix | Should fix][Axis] file:line (and peer file:line) — concrete problem → minimal fix
```

- Triage: `Must fix` (Correctness / Security defects) vs `Should fix` (Readability / Performance / Coverage).
- Report `"No supported findings in examined scope"`—never claim code is `"bug-free"`.
- Explicitly note unexamined areas and essential unknowns (static review limits).

---

## 5. Code Review Reception Rules (for Implementers)

When receiving review feedback:
1. **No performative agreement**: Never reply `"You're absolutely right!"` or filler thanks.
2. **Verify before implementing**: Check each item against codebase reality, compatibility, and YAGNI (`grep` actual usage).
3. **Clarify unclear items first**: Stop and ask before implementing partial/ambiguous batches.
4. **Push back with evidence**: If a suggestion breaks existing behavior or violates scope, state the technical reason clearly.
5. **Fix cleanly**: Apply blocking issues first, one targeted change at a time, and verify deterministically (exit code `0`).
