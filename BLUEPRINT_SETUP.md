# AI Project Blueprint — Setup

> Delete this file in the new project after setup.

## One-time: make this folder a GitHub template

1. Push this folder as its own private repository, e.g. `ai-project-blueprint`.
2. GitHub → repository **Settings** → tick **Template repository**.
3. Every new project: **Use this template → Create a new repository**, then clone it.

Without GitHub: copy all files, including the hidden `.cursor/` and `.github/` folders, into the new repository root.

## New project (≈10 minutes)

1. In the first AI chat inside the new repo, send:

   ```text
   Fill every <placeholder> in AGENTS.md, docs/architecture.md (AD-01 … AD-04), docs/session_handoff.md, TODO.md and README.md for this project: <stack, versions, shell> — <3 sentences on the architecture and modules>. Keep the structure and rules unchanged.
   ```

2. Review the result: AGENTS.md §1–§2 (commands, folders, ADR index) and the four starting ADRs.
3. Paste `docs/dev_ai.md` §2 into the Claude Project instructions / Gem / custom instructions.
4. Choose and add a `LICENSE` (not part of the blueprint — the right license differs per project).
5. Delete this file and make the first commit.

## Files

| File | Purpose | Loaded by AI |
| :--- | :--- | :--- |
| `AGENTS.md` | Rules, stack, commands, module boundaries, ADR index, doc ownership, Pitfalls | Every session |
| `docs/session_handoff.md` | Current state pointer (≤ 120 lines) | Every session |
| `docs/architecture.md` | Decisions with Status | When touching covered files |
| `TODO.md` | Roadmap + open bugs | When planning |
| `docs/dev_ai.md` | Session reset, model switching, prompts | When switching chats/models |
| `CHANGELOG.md`, `README.md` | History and human setup | No (search on demand) |
| `CLAUDE.md`, `GEMINI.md` | Auto-load AGENTS + handoff in Claude Code / Gemini CLI (`@` imports) | Automatic |
| `.cursor/rules/core.mdc`, `.github/copilot-instructions.md` | Same pointer for Cursor / Copilot | Automatic |

## Daily use

- **Start a chat:** `Read AGENTS.md and docs/session_handoff.md. Summarize the active state in 3 bullets, then start item #1 in §3.`
- **End of a sub-version / chat too long:** `docs/dev_ai.md` §3.
