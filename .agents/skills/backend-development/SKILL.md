---
name: backend-development
description: >-
  Backend engineering procedures for API scaffolding, parse-once validation, auth/authz security, SQL optimization, atomic transactions, and resilient external integrations with clean architecture.
---

# Backend Development Skill

Provides security-hardened, token-optimized implementation standards for Senior Backend Engineers.

---

## ⚡ Token Optimization Note (Implementation-Only Mode)
By default, backend engineers operate in **Implementation-Only Mode**:
- Do not write, execute, or read unit test files unless explicitly requested by the user (`"write test"`, `"unit test"`, etc.).
- Rely on strict schema validation models (Pydantic, Zod) and static type/lint checks (`mypy --quick`, `ruff check`, `tsc --noEmit`) with exit code `0` for deterministic baseline verification.

---

## 1. Core Workflows & Procedures

### Workflow 1: API Scaffolding & Parse-Once Validation
1. Read contracts from `docs/ARCHITECTURE.md` or OpenAPI specs; confirm installed dependencies before importing.
2. **Parse once at the boundary**: Validate wire input into strict typed models (e.g., Pydantic `extra="forbid"`, Zod `.strict()`). Pass the **parsed object** downstream—never spread raw request bodies.
3. Reject partial numeric parses (`"12abc"`), unsafe integers, unexpected properties, and oversized payloads; enforce body size limits before parsing.
4. Use standardized HTTP status codes (`200`, `201`, `204`, `400`, `401`, `403`, `404`, `409`, `422`, `429`, `500`) and uniform JSON error envelopes:
   ```json
   {
     "error": {
       "code": "RESOURCE_NOT_FOUND",
       "message": "Resource was not found",
       "details": {}
     }
   }
   ```

### Workflow 2: Security, Auth & Clean Architecture Layering
- **Controller/Router**: Parses requests, enforces request limits, invokes services.
- **Service/Domain**: Holds pure business logic, authorization rules, and orchestration.
- **Repository/Data**: Encapsulates parameterized queries, transactions, and persistence (no raw DB calls in controllers).
- **Authentication**: Verify token signatures, fixed algorithm, exact `issuer`/`audience`, and required claims *before* trusting identity. Never accept caller-selected algorithms. Use maintained password hashing (prefer Argon2id) and atomic refresh-token rotation storing only digests.
- **Authorization**: Enforce owner/tenant predicates directly inside DB queries/mutations to avoid check-then-write races. Allowlist writable fields; never add implicit admin bypasses.
- **Secrets & Logging**: Load secrets from env/secret manager and fail fast if missing (without printing values). Never log raw tokens, passwords, credentials, request bodies, or full DB exceptions.

### Workflow 3: Database Query Performance & Transactions
- Use parameterized queries exclusively; never concatenate user input into SQL or shell commands.
- Eliminate N+1 queries via eager loading/joins or bounded batch fetches.
- Wrap multi-table mutations in atomic transactions with explicit rollback handling.
- When optimizing slow SQL, inspect query plans against representative data and preserve exact query semantics.

### Workflow 4: Resilient External Service Integration
- **Classify responses**: Terminal client errors (`400`, `401`, `403`, `404`) → do not retry. Transient errors (`408`, `429`, `500`, `502`, `503`, `504`) → retry with backoff.
- **Replay safety**: Retry ONLY idempotent/replay-safe operations (`GET`, `HEAD`, `OPTIONS`, `PUT`, `DELETE`, or explicit idempotency-keyed writes).
- **Honor upstream hints**: Treat `Retry-After` / reset headers as minimum waits; never truncate them. Use capped exponential backoff with full jitter and a hard total-elapsed deadline.
- **SSRF & resource guards**: Restrict outbound schemes/hosts/redirects/timeouts/response sizes; release unused response bodies before sleeping.

---

## 2. Backend Verification Checklist
- [ ] All inputs parsed once with strict schemas; downstream handlers use only validated data.
- [ ] Authz owner/tenant predicates enforced atomically; queries parameterized; no secrets logged.
- [ ] External retries bounded, replay-safe, and respect `Retry-After`.
- [ ] Static type checker & linter pass with exit code `0` (`mypy --quick`, `ruff check`, or `tsc --noEmit`).
- [ ] Strict Zero-Test Policy observed: tests written/run ONLY on explicit user opt-in.
- [ ] No hardcoded credentials, secret keys, or absolute local paths.
