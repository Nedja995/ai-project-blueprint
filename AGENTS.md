# AGENTS.md — Engineering Rules & Context Boundaries

> **Boot Sequence:** Read `docs/session_handoff.md` before any action. Read the ADRs listed in §2 that cover the files you will touch (`docs/architecture.md`) before changing them.
> **Source of truth:** the repository on disk. Copies of these docs elsewhere (Claude Project knowledge, Gems, chat uploads) may be stale.

---

## 1. Project Identity & Stack

- **Project:** `<project-name>` — `<1-line domain description>`
- **Stack:** `<Language + version, framework, runtime, build tool, package manager>`
- **Shell:** `<e.g., Windows cmd.exe | Linux bash>` — always give single-line commands.
- **Verification commands:**
  - Test: `<e.g., npm test | pytest -q | cargo test | go test ./...>`
  - Coverage: `<e.g., npm run test:coverage | pytest --cov=src>`
  - Lint / types: `<e.g., npm run lint | ruff check . && mypy src>`
  - Build: `<e.g., npm run build | uv build | docker build .>`

---

## 2. Module Boundaries & ADR Index

Respect module isolation. Never add a top-level module without a new ADR.

```text
<project-root>/
├── src/
│   ├── <core>/        # Pure logic. ZERO I/O, network, UI/DOM, framework imports.
│   ├── <adapters>/    # DB, HTTP, OS, storage, browser/platform APIs.
│   └── <entry>/       # CLI, API handlers, UI, workers. Calls core + adapters.
├── tests/             # Unit tests (mocked boundaries) and integration tests.
└── docs/              # architecture.md, session_handoff.md, dev_ai.md
```

- `<core>`: `<boundary rule, e.g., deterministic, testable without network or disk>`
- `<adapters>`: `<boundary rule, e.g., wrap every external call in fail-open / retry guards>`
- `<entry>`: `<boundary rule, e.g., no business logic; decisions live in core>`

### 2b. Platform Constraints *(optional — delete if none)*

Runtime or platform rules that shape every change (e.g., browser manifest versions, mobile OS lifecycles, GUI thread rules, store policies).

- `<constraint — consequence for the code>`

**ADR index** (titles only — status and details live in `docs/architecture.md`):

| ADR | Title | Covers |
| :--- | :--- | :--- |
| AD-01 | `<Repository layout & build>` | `<paths>` |
| AD-02 | `<Module isolation>` | `<paths>` |
| AD-03 | `<Error handling & safety>` | `<paths>` |
| AD-04 | Quality & test-first gate | `tests/` |

---

## 3. Engineering & Quality Gates

- **Docs Describe Code:** docs state only what exists in code today. Planned designs are marked `Partial` / `Not implemented` in `docs/architecture.md`. Never call a feature "verified" without locating its implementation and running the verification commands. When docs and code disagree, code is the truth — report the divergence and fix the doc.
- **Test-First Bug Gate:** every confirmed bug gets a test with the **correct** expected result, marked as expected-failure and named `B-xx: <short desc>`:
  - Jest: `test.failing('B-01: …', …)` · Pytest: `@pytest.mark.xfail(strict=True, reason="B-01")` · other: a regression test guarded by the bug ID.
  - The fix makes the marker fail, forcing its removal in the fixing commit.
  - Decision logic lives in `<core>` as pure functions so it is testable; code that needs a real runtime (DOM, device, GUI) gets a manual check listed in `TODO.md`.
- **Mock external boundaries:** unit tests never hit live networks, real SaaS APIs or production data.
- **No speculative code:** no unused helpers, dead abstractions or placeholder stubs — a helper arrives with the feature and test that use it.
- **No secrets** in the repo or in git remote URLs.
- **Scope:** work only on the active task in `docs/session_handoff.md` §3. Findings outside it are registered in `TODO.md`, not fixed inline.
- **Decisions:** items marked `[DECISION]` get options + trade-offs + a recommendation; wait for the user before coding.
- **Definition of Done (per sub-version):** tests green, lint without errors, build succeeds, docs synced (§4), one commit per sub-version (the user commits).

---

## 4. Doc Sync Rule (one fact = one owner)

Every change updates the owner of each affected fact, in the same change. Other files reference by ID (`AD-xx`, `B-xx`) — never copy the description.

| Fact | Owner | Never put it in |
| :--- | :--- | :--- |
| Stack, commands, module boundaries, rules, Pitfalls | `AGENTS.md` | handoff, dev_ai |
| Decisions, their **Status**, changes (`old → new, date, reason`) | `docs/architecture.md` | handoff, TODO |
| Current focus, last measured baseline, next 1–3 IDs, blockers, do-not-raise list | `docs/session_handoff.md` (≤ 120 lines, overwrite) | history, roadmap |
| Roadmap, active tasks, **open** bugs | `TODO.md` | closed bugs |
| Completed work, closed bugs, release history | `CHANGELOG.md` (not loaded in AI chats) | — |
| Human setup, install, deploy | `README.md` (not loaded in AI chats) | project tree (link to §2 instead) |

- A changed decision is written explicitly — `*(Changed YYYY-MM-DD: old → new. Reason: …)*` — never silently overwritten.
- Won't-fix and known-issue bugs move to `CHANGELOG.md` **and** get a line in the handoff's Do-Not-Raise list.

---

## 5. Pitfalls (lessons learned — do not repeat)

Format: `- <imperative rule> — <root cause> (YYYY-MM-DD)`. Add a line whenever a mistake costs time; never delete one without the user's OK.

- `<none yet>`
