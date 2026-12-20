---
name: frontend-development
description: >-
  Frontend development workflows for anti-slop UI architecture, complete production UI states, typed network contracts, race-safe async handling, and WCAG 2.2 AA accessibility compliance.
---

# Frontend Development Skill

Provides production-grade UI/UX, typed network-boundary, and accessibility standards for Senior Frontend Engineers.

---

## ⚡ Token Optimization Note (Implementation-Only Mode)
By default, frontend engineers operate in **Implementation-Only Mode**:
- Do not write, execute, or read component unit test files unless explicitly requested by the user (`"write test"`, `"test this"`, etc.).
- Rely on TypeScript static type checking (`tsc --noEmit`) and runtime schema contracts for deterministic baseline verification.

---

## 1. Core Workflows & Procedures

### Workflow 1: Component Architecture & Anti-Slop Design Discipline
1. Ground implementation in `docs/PRD.md`, existing design tokens, and repo component conventions—never ship generic boilerplate UI or invent a conflicting visual system.
2. Compose screens modularly (Atoms → Molecules → Organisms → Pages) with responsive layouts across mobile, tablet, and desktop.
3. Preserve visual stability (reserve space for media/async content to prevent CLS) and handle edge content gracefully (truncate long text with accessible full value, image fallbacks, number/date formatting, pagination/virtualization for large lists).

### Workflow 2: Complete Production UI State Matrix
For every screen/component that loads, lists, searches, submits, or saves data, implement all applicable states:
- **First Use / Empty**: Explain purpose + clear primary CTA (not just `"No data"`).
- **Filtered / Search Empty**: Distinguish from true empty and offer a **Clear filters** action.
- **Loading**: Content-shaped skeletons / inline spinners without blocking unrelated UI.
- **Partial**: Render loaded sections while isolating failed subsections.
- **Error**: Plain-language message + recovery action (Retry/Edit); preserve user input; never display raw stack traces or internal codes.
- **Offline**: Indicate lost connection; keep cached content visible; safe auto-retry when reconnected.
- **Validation**: Validate on blur/submit (not every keystroke); place field-adjacent guidance explaining how to fix.
- **Permission / Plan Missing**: Explain what is missing and keep allowed UI usable.
- **Busy Action**: Disable trigger + show progress to prevent duplicate submissions.
- **Success**: Confirm briefly in place; offer **Undo** for destructive actions where supported.

### Workflow 3: Typed Network Boundary & Race-Safe Async
- **Single fetch boundary**: Route all HTTP calls through one centralized `apiClient` module—never scatter raw `fetch`/`axios` inside UI components.
- **Parse, don't validate**: Parse `unknown` wire JSON into trusted domain types at the boundary with runtime schemas (Zod/Valibot/etc.). Do not trust compile-time generics (`get<T>`) alone.
- **One envelope & normalized error**: Unwrap `{ data }` / throw a single typed `ApiError` (status, machine code, field errors). Use branded domain IDs where IDs could be swapped silently.
- **Race-safe async**: Separate server cache state (TanStack Query/SWR) from local UI state; cancel stale requests with `AbortController` / cleanup flags; ignore `AbortError`; debounce search inputs; deduplicate identical in-flight calls; retry only explicitly replay-safe transient failures.

### Workflow 4: Accessibility (WCAG 2.2 AA) & Forms
- **Perceivable**: Text contrast ≥ `4.5:1` (`3:1` large text & UI controls); never convey meaning by color alone; provide `alt` text and `aria-label` for icon-only controls.
- **Operable**: Interactive targets ≥ `24×24px` (WCAG 2.2 AA; aim for `44×44px` usability target); logical keyboard tab order; visible `focus-visible` rings; respect `prefers-reduced-motion`.
- **Understandable & Robust**: Semantic HTML (`<button>`, `<nav>`, `<main>`, `<header>`); visible `<label>`s; link inline errors via `aria-describedby`; set document `lang`.

---

## 2. Frontend Verification Checklist
- [ ] Existing design system/tokens reused; responsive across mobile, tablet, and desktop.
- [ ] All applicable UI states from Workflow 2 implemented (beyond happy path).
- [ ] Single typed `apiClient` parses wire responses at boundary; `AbortController` handles stale requests.
- [ ] WCAG 2.2 AA contrast, keyboard focus, target size, semantic HTML, and `aria-describedby` checked.
- [ ] Static type check passes with exit code `0` (`tsc --noEmit`).
- [ ] Strict Zero-Test Policy observed: tests written/run ONLY on explicit user opt-in.
