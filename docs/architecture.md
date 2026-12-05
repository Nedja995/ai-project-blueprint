# Architecture Decision Records (ADR) — <Project Name>

Permanent boundaries and technical decisions. Contributors and AI assistants follow every ADR even where existing code does not comply yet — the **Status** line says how far the code is.

- **Status legend:** `Implemented` | `Partial (<what is missing>)` | `Not implemented`
- **Change format:** `*(Changed YYYY-MM-DD: old → new. Reason: …)*` — never silently overwrite a past decision.
- Keep each ADR short: invariants, not tutorials. Add new ADRs at the end and to the index in `AGENTS.md` §2.

---

## AD-01: Repository Layout & Build Pipeline

- **Status:** `Not implemented`
- **Decision:**
  - `<e.g., single repository, flat src/ layout, one build entry point: …>`
  - Missing required assets or config fail the build loudly.
- **Rationale:** `<1–2 lines>`

---

## AD-02: Module Isolation

- **Status:** `Not implemented`
- **Decision:**
  - `<e.g., src/core/ has zero I/O or framework dependencies>`
  - `<e.g., external integrations live only in src/adapters/>`
- **Rationale:** `<1–2 lines>`

---

## AD-03: Error Handling, Safety & Observability

- **Status:** `Not implemented`
- **Decision:**
  - `<fail-open vs. fail-closed boundaries>`
  - `<logging approach; telemetry policy>`
- **Rationale:** `<1–2 lines>`

---

## AD-04: Quality & Test-First Gate

- **Status:** `Not implemented`
- **Decision:**
  - Logic in `src/<core>/` is covered by unit tests in `tests/` with mocked external APIs; coverage threshold `<n %>`.
  - Every confirmed bug gets an expected-failure test named after its ID (`B-xx`) and an entry in `TODO.md` → Open Bugs before the fix.
- **Rationale:** keeps the suite green until the fix lands and forces marker removal when it does.
