# AI Project Blueprint — Setup

> Delete this file in the new project after setup.

## One-time: make this folder a GitHub template

1. Push this folder as its own private repository, e.g. `ai-project-blueprint`.
2. GitHub → repository **Settings** → tick **Template repository**.
3. Every new project: **Use this template → Create a new repository**, then clone it.

Without GitHub: copy all files, including the hidden `.cursor/` and `.github/` folders, into the new repository root.

## New project (≈10 minutes)

1. In the first AI chat inside the new repo, send one of:

   - **A preset exists for the stack** (`presets/`):

     ```text
     Fill every <placeholder> in AGENTS.md, docs/architecture.md, docs/session_handoff.md, TODO.md and README.md using presets/<preset>.md, adapted to this project: <3 sentences on the architecture and modules>. Keep the structure and rules unchanged, then delete the presets/ folder.
     ```

   - **No preset:**

     ```text
     Fill every <placeholder> in AGENTS.md, docs/architecture.md (AD-01 … AD-04), docs/session_handoff.md, TODO.md and README.md for this project: <stack, versions, shell> — <3 sentences on the architecture and modules>. Keep the structure and rules unchanged, then delete the presets/ folder.
     ```

2. Review the result: AGENTS.md §1–§2b (commands, folders, platform constraints, ADR index) and the starting ADRs.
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
| `presets/*.md` | Stack-specific values for §1–§3, starter ADRs, Pitfalls — used once at setup, then deleted | Setup only |

## Presets

| Preset | Stack | Source project |
| :--- | :--- | :--- |
| `presets/js-webextension.md` | JS browser extension — MV3 (Chrome, Edge, Safari) + Firefox MV2, webpack, Jest | vi-safety-extension |
| `presets/python-uv-desktop.md` | Python desktop app — uv, Pydantic v2, Tkinter/ttk MVVM, pytest, mypy strict, PyInstaller | DSClinic |

New preset: copy the blocks of an existing one (`→ AGENTS.md §1`, `§2`, `§2b`, `§3`, `§5`, starter ADRs, README prerequisites) and fill them from a project whose docs already work. Improve a preset when a project adds a Pitfall that applies to the whole stack.

## Daily use

- **Start a chat:** `Read AGENTS.md and docs/session_handoff.md. Summarize the active state in 3 bullets, then start item #1 in §3.`
- **End of a sub-version / chat too long:** `docs/dev_ai.md` §3.
