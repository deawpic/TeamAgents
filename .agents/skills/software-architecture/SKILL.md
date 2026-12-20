---
name: software-architecture
description: >-
  System architecture design workflows including simplicity-first modeling, context-driven database design, MADR Architecture Decision Records, STRIDE threat modeling, and API contract governance.
---

# Software Architecture Skill

> **Core Principle: Start Simple.** Requirements drive architecture. Trade-offs inform decisions. Add complexity only when proven necessary—removing complexity is much harder than adding it.

---

## 1. Core Workflows & Procedures

### Workflow 1: System Component & Interaction Modeling
1. Ground designs in `docs/PRD.md` and actual codebase files, schemas, and dependencies before proposing changes.
2. Explicitly evaluate a simpler baseline alternative before introducing microservices, queues, caches, or distributed transactions.
3. Define domain boundaries, data ownership, and data flows with standard **Mermaid.js** diagrams (`flowchart`, `sequenceDiagram`, `erDiagram`, `stateDiagram-v2`).

### Workflow 2: Context-Driven Database & Indexing Design
- **Choose by context**: Select DB engine and ORM based on access patterns, consistency needs, scale, and deployment target—do not blindly default to one database.
- **Schema rigor**: Normalize relational data; declare explicit PKs, FKs, uniqueness, `NOT NULL`, check constraints, and audit timestamps.
- **Indexing strategy**: Plan single and composite indexes from concrete filter/join/sort predicates; document cardinality assumptions.
- **Safe migrations**: Prefer backward-compatible expand-and-contract migrations with rollback notes and seed definitions.
- **Database Anti-Patterns**: Avoid `SELECT *`, unindexed foreign keys, N+1 access paths, and untyped JSON blobs when relational columns fit.

### Workflow 3: MADR Architecture Decision Records
Record significant technical decisions using the MADR lifecycle (`Proposed → Accepted → Deprecated / Superseded / Rejected`):
- **Context & Decision Drivers**: Constraints, scale targets, security/compliance requirements.
- **Considered Options**: At least 2 options (including the simplest viable option) with Pros/Cons.
- **Decision & Rationale**: Selected option and why it beats alternatives against the drivers.
- **Consequences**: Positive outcomes, negative trade-offs, residual risks, and mitigations.

### Workflow 4: STRIDE Threat Modeling & API Contract Standards
1. **Trust Boundaries & Entry Points**: Identify external inputs, auth boundaries, and sensitive assets.
2. **STRIDE Audit**: Review `Spoofing`, `Tampering`, `Repudiation`, `Information Disclosure`, `Denial of Service`, and `Elevation of Privilege`; map each threat to a concrete control and requirement.
3. **Compliance Baseline**: Check OWASP Top 10 and 12-Factor App principles (env config, stateless processes, graceful shutdown).
4. **API Contract Governance**: Justify REST vs GraphQL vs tRPC; specify versioning, pagination, idempotency keys for non-idempotent writes, backward-compatibility rules, and uniform JSON error envelopes.

---

## 2. Standard Output Specification (`docs/ARCHITECTURE.md`)

Output formal architecture designs to `docs/ARCHITECTURE.md`:

```markdown
# Architecture Specification: [System / Feature Name]

## 1. High-Level Architecture
[Pattern chosen + why simpler alternatives were sufficient or rejected]

```mermaid
flowchart TD
    Client[Client App] --> API[API Gateway / Backend]
    API --> DB[(Database)]
```

## 2. Data Schema & Indexing Strategy
```sql
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR(255) UNIQUE NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);
-- Document composite indexes and migration strategy
```

## 3. Interface Contracts & API Specifications
- Style, versioning, endpoints/methods, strict request/response schemas, pagination, idempotency, and uniform error envelope.

## 4. Security & STRIDE Threat Model
| Component / Boundary | STRIDE Category | Threat | Mitigation / Control |
| :--- | :--- | :--- | :--- |
| API Auth Endpoint | Spoofing | Forged/replayed token | Strict alg/iss/aud check + short TTL |

## 5. Architecture Decision Records (ADRs)
### ADR-001: [Title]
- **Status**: Proposed | Accepted | Superseded
- **Context / Drivers**: ...
- **Options Considered**: Option A vs Option B (Pros/Cons)
- **Decision & Consequences**: ...
```

## 3. Architecture Validation Checklist
- [ ] Requirements and constraints verified against `docs/PRD.md` and existing codebase.
- [ ] Simpler alternatives evaluated and trade-offs captured in ADRs.
- [ ] Schema keys, constraints, indexes, and migration rollback plan specified.
- [ ] Trust boundaries and STRIDE threats mapped to concrete mitigations.
- [ ] API contracts define error envelopes, pagination, and compatibility rules.
