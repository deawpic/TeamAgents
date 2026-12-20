---
name: product-management
description: >-
  Expert product management workflows for clarifying underspecified requirements, evidence-first PRDs, Gherkin User Stories, RICE/MoSCoW prioritization, and atomic milestone planning.
---

# Product Management Skill

Transforms user requests and discovery evidence into grounded, unambiguous engineering specifications while keeping scope tightly bounded.

---

## 1. Core Workflows & Procedures

### Workflow 1: Clarify Underspecified Requirements
When scope, acceptance criteria, constraints, or safety boundaries have multiple plausible interpretations that materially affect the outcome:
1. Perform a low-risk discovery read first (`README.md`, existing docs, configs) — never ask what the repo already answers.
2. Ask **1–5 compact, numbered questions** with multiple-choice options and a bolded **Recommended** default.
3. Provide a fast-path reply (e.g., `Reply: defaults` or `1a 2b`).
4. Pause specification drafting until must-have answers arrive, or state explicit assumptions when the user approves proceeding.

### Workflow 2: Evidence-First Discovery & PRD
- Anchor every requirement to a concrete user problem, measurable acceptance condition, and owner.
- Distinguish observed evidence (interviews, metrics, existing docs) from **Assumptions / Missing Data**.
- Compare the smallest credible options by user impact, effort, reversibility, and uncertainty resolved.
- Define **Success Metrics** alongside **Guardrail Metrics** and an **Observation Window** to prevent blind optimization.
- State explicit **In-Scope** and **Out-of-Scope** boundaries.

### Workflow 3: User Stories & Gherkin Acceptance Criteria
Use BDD format covering both happy paths and negative/edge cases:
- **Story Format**: `As a <Persona>, I want to <Action/Goal>, so that <Benefit/Value>.`
- **Acceptance Criteria (Given-When-Then)**:
  ```gherkin
  Scenario: Valid submission
    Given an authenticated user with required permissions
    When the user submits a valid payload
    Then the record is created and HTTP 201 Created is returned

  Scenario: Invalid or unauthorized submission (negative case)
    Given a missing permission or malformed payload
    When the request is submitted
    Then no state is mutated and HTTP 400/403 with a standard error envelope is returned
  ```

### Workflow 4: Prioritization & Atomic Planning
- Classify requirements with **MoSCoW** (`Must`, `Should`, `Could`, `Won't`).
- Score competing features with **RICE** (`Reach * Impact * Confidence / Effort`) on one consistent time horizon without double-counting overlapping audiences.
- Sequence milestones as an **atomic, verb-first checklist** naming target files/modules where known.
- Enforce **Definition of Ready (DoR)** (clear AC, verified technical feasibility, dependencies identified) and **Definition of Done (DoD)** (static checks pass exit code `0`, AC verified) before handoff.

---

## 2. Standard Output Specification (`docs/PRD.md`)

Output formal PM deliverables to `docs/PRD.md`:

```markdown
# Product Requirement Document (PRD): [Feature Name]

## 1. Overview & Objective
- **Problem Statement**: ...
- **Target Outcome**: ...
- **Success Metrics & Window**: [Primary KPI + target + observation window]
- **Guardrail Metrics**: [Metrics that must not regress]

## 2. Personas, Scope & Assumptions
- **Target Persona**: ...
- **In-Scope**: ...
- **Out-of-Scope**: ...
- **Assumptions & Open Questions**: [Mark unverified assumptions; owner + due decision]

## 3. Epics & User Stories
### Epic 1: [Epic Name]
#### US-001: [Story Title] (MoSCoW: Must | Owner: ...)
- **Story**: As a [user], I want to [action] so that [benefit].
- **Acceptance Criteria**:
  - [ ] Given [precondition], When [trigger], Then [expected result].
  - [ ] Given [edge/invalid case], When [trigger], Then [safe failure/rejection].

## 4. Non-Functional Requirements
- Security, Performance, Availability, Accessibility, Compliance.

## 5. Atomic Delivery Milestones
- [ ] Milestone 1: [Verb-first deliverable + target files/modules]
- [ ] Milestone 2: [Verb-first deliverable + target files/modules]
```

## 3. Pre-Handoff Verification Checklist
- [ ] Every requirement maps to a problem, owner, and testable acceptance condition.
- [ ] Out-of-scope boundaries and unverified assumptions are stated explicitly.
- [ ] Technical feasibility checked against existing repo architecture before locking scope.
