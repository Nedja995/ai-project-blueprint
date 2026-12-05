# Session Handoff — <Project Name>

> **Rule:** every line must be true right now. **Overwrite, never append.** Soft cap **120 lines**.
> Reference decisions and bugs by ID (`AD-xx`, `B-xx`) — never copy their descriptions here.
> **Source of truth:** the repository on disk; uploaded copies of this file may be stale.

---

## 1. Active Pointer

- **Project:** `<project-name>` | **Branch:** `<main>` | **Last release/tag:** `<v0.0.0>` | **Last commit:** `<hash>`
- **Active milestone:** `TODO.md` → `<v0.1.0 — Title>`
- **Current focus:** `<1 sentence: the active task or mid-task state>`

---

## 2. Last Measured Verification Baseline (`<YYYY-MM-DD>`)

| Check | Command | Measured result |
| :--- | :--- | :--- |
| Tests | `<cmd>` | `<not run yet>` |
| Coverage | `<cmd>` | `<not run yet>` |
| Lint / types | `<cmd>` | `<not run yet>` |
| Build | `<cmd>` | `<not run yet>` |

---

## 3. Next Queue (execute in order)

1. **`<Task/Bug ID>`**: `<1-line action + target file(s)>`
2. **`<Task/Bug ID>`**: `<1-line action + target file(s)>` `[DECISION]` *(stop and ask the user)*
3. **`<Task/Bug ID>`**: `<1-line action + target file(s)>`

---

## 4. Blockers, Open User Decisions & Do-Not-Raise

- **Blockers / open decisions:** `<none>`
- **Do-not-raise (user decisions):** `<none>` *(e.g., `B-04 won't fix (2026-12-04)`; `keep X until Y (user, date)`)*

---

## 5. Mid-Task Scratchpad (clear when the task completes)

- **Uncommitted touched files:** `<none>`
- **Verified / failed so far:** `<none>`
- **Exact next edit or command:** `<only filled during an emergency mid-task reset — see docs/dev_ai.md §3>`
