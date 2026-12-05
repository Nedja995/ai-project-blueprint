# AI Workflow — Context Loading, Session Resets & Model Switching

How to work across **Claude**, **Gemini / AI Studio / Gems**, **ChatGPT / Codex**, **Cursor**, **Copilot** or local LLMs without losing context or creating contradicting docs.

---

## 1. Context Loading Matrix

| Work type | Load | Skip |
| :--- | :--- | :--- |
| Routine bugfix / feature | `AGENTS.md` + `docs/session_handoff.md` + ADRs covering the touched files + target source files | `README.md`, `CHANGELOG.md` |
| Architecture / schema / dependency change | `AGENTS.md` + `docs/session_handoff.md` + all of `docs/architecture.md` | `README.md`, `CHANGELOG.md` |
| Planning / picking the next task | `AGENTS.md` + `docs/session_handoff.md` + `TODO.md` | `README.md`, `CHANGELOG.md` |
| Investigating a regression | the above + search `CHANGELOG.md` for the bug ID | — |
| CLI / IDE agents | automatic via `CLAUDE.md`, `GEMINI.md`, `.cursor/rules/core.mdc`, `.github/copilot-instructions.md` | — |

Keep `docs/architecture.md` short enough that loading it is never a reason to skip it — most doc/code drift comes from an assistant that never read the ADR.

---

## 2. Universal System Instruction

Paste into Claude Project instructions, a Gem, or ChatGPT custom instructions:

```text
Role: Principal Software Engineer.
- Read AGENTS.md and docs/session_handoff.md before touching any file; follow them exactly.
- Write clean, deterministic, strictly scoped code. No placeholder stubs or speculative helpers.
- Docs Describe Code: never claim behaviour exists or is verified without reading the code and running the verification commands.
- Items marked [DECISION]: give options with trade-offs and a recommendation, then wait for approval.
- Name exact file paths and give single-line shell commands for verification.
- Every change updates the owning doc per AGENTS.md §4.
```

---

## 2b. Claude Project Setup (claude.ai / Claude desktop)

One Claude Project per repository. Fill the `<…>` values once; keep this section in sync if they change.

- **Name:** `<Project Name>`
- **Description:** `<1 line: what the app is, stack>` — repo `<absolute path on disk>`
- **Instructions** (Project → Instructions), paste:

```text
# Project
- Repository root on disk: <absolute path>
- GitHub: <url or "not created yet">
- Environment: <Windows cmd.exe / bash>, VS Code. Give single-line commands.

# Rules
- Before any code: read AGENTS.md and docs/session_handoff.md from the repository on disk. The repository is the source of truth; uploaded copies may be stale.
- Follow AGENTS.md exactly: module boundaries, quality gates, doc sync rule (§4), scope (handoff §3 only).
- Docs Describe Code: never claim behaviour exists or is verified without reading the code and running the verification commands.
- Items marked [DECISION]: give options with trade-offs and a recommendation, then wait for approval.
- Minimal, strictly scoped changes; no speculative helpers; name exact file paths.
- The user commits and pushes; never commit unless asked.
```

- **Folder access:** Claude desktop → add the repository folder to the chat (`+` → Add folder), so the assistant reads and edits the real files.
- **Project knowledge:** upload nothing — the assistant reads the docs from disk. Only without folder access: upload `AGENTS.md` and `docs/session_handoff.md`, and re-upload them after every sub-version (§3 Case 1, step 4).
- **Memory:** each Claude Project keeps its own memory; the docs, not the memory, are the record.
- **First chat:** the prompt in §3 Case 1, step 5.

---

## 3. Protocol A — Starting a New Chat

### Case 1: clean boundary (end of a sub-version)

1. Run tests, coverage, lint, build; write the measured numbers into `docs/session_handoff.md` §2.
2. Sync docs per `AGENTS.md` §4: completed tasks and closed bugs `TODO.md` → `CHANGELOG.md`; ADR Status lines current.
3. Overwrite `docs/session_handoff.md` (≤ 120 lines; §5 empty).
4. Commit. If you use a web UI with uploaded copies (Claude Project knowledge, Gems), re-upload the changed docs.
5. New chat prompt:

```text
Read AGENTS.md and docs/session_handoff.md. Summarize the active state in 3 bullets, then start item #1 in §3.
```

### Case 2: emergency mid-task reset (context full, answers degrading)

Paste into the old chat before leaving it:

```text
Stop coding. Update ONLY docs/session_handoff.md §5: uncommitted touched files, what was verified, what failed, and the exact next edit or command. Keep the file under 120 lines.
```

Then open a new chat with the Case 1 prompt.

---

## 4. Protocol B — Switching Models or Providers

- **Architect → Builder:** use the strongest reasoning model for ADRs, `[DECISION]` items, bug reproduction tests and review; use a faster model or CLI agent for clearly specified items in handoff §3.
- **Cross-provider audit** after a large change — new session on a different provider with only `AGENTS.md`, `docs/architecture.md` and the `git diff`:

```text
Audit this diff strictly against AGENTS.md and docs/architecture.md. Report only violated boundaries, missing safety guards, untested edge cases, or docs that no longer match the code.
```
