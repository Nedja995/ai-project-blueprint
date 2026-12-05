# AI Project Blueprint — How to Use

A set of docs that lets any AI assistant (Claude, Gemini, ChatGPT, Cursor, Copilot) pick up a project where the last session stopped: rules in `AGENTS.md`, current state in `docs/session_handoff.md`, decisions in `docs/architecture.md`, work in `TODO.md`.

This file and `tools/`, `presets/`, `LICENSE` stay in the blueprint — they are not copied into projects.

---

## New project — step by step

You need: **Python 3.10+** and **git**, and an AI assistant that can read your project folder (Claude Code, Claude desktop with the folder added, Gemini CLI, Cursor or Copilot in VS Code).

1. **Create the project.** Open `cmd` in this blueprint folder and run:

   ```text
   python tools\blueprint.py new
   ```

   Answer the questions:
   - **Project name** — e.g. `Recipe Box`
   - **Folder** — where the project goes (must be new or empty)
   - **Preset** — the kind of project (`python-uv-desktop`, `js-webextension`, or `none`)
   - **What does the app do?** — 1–3 sentences: purpose, main screens or modules, where data is stored

   The tool copies the docs, fills in the name, folder, package name and shell, runs `git init`, and prints a **prompt**.
2. **Let the AI fill the rest.** Open the new folder in VS Code, start your AI assistant there, and paste the printed prompt. The AI writes the commands, folder structure, rules and first decisions for your project, adds a `.gitignore`, and deletes `presets/`.
3. **Check.** Run the command from the end of the prompt:

   ```text
   python <blueprint>\tools\blueprint.py check <project folder>
   ```

   It lists every `<placeholder>` still left. Fix or ask the AI until it says `0 placeholder(s) left`.
4. **Read two things yourself:** `AGENTS.md` §1–§2b (commands, folders, platform rules) and the decisions in `docs/architecture.md`. Change anything that is not how you want to work.
5. **Finish:** add a `LICENSE` of your choice, make the first commit, and set up your AI: Claude Project → fill and follow `docs/dev_ai.md` §2b; other tools (Gem, ChatGPT custom instructions) → paste `docs/dev_ai.md` §2.

---

## Existing project — adopt the blueprint

1. Commit everything first, so the change is one reviewable `git diff`.
2. In the project, start an AI chat and send:

   ```text
   Restructure this project's AI docs to the blueprint in <blueprint folder> without losing any fact. Use the blueprint's file set and AGENTS.md §4 ownership table: move each fact to its single owner, remove duplicates, keep all ADRs with their Status and change notes, move closed bugs from TODO.md to CHANGELOG.md, put won't-fix decisions in the handoff Do-Not-Raise list, add CLAUDE.md / GEMINI.md / Cursor / Copilot pointers. Show the plan first and wait for my OK.
   ```

3. Review the plan, approve, then review `git diff` before committing.

---

## Daily use

- **Start a chat:** `Read AGENTS.md and docs/session_handoff.md. Summarize the active state in 3 bullets, then start item #1 in §3.`
- **End of a sub-version, or the chat got too long:** `docs/dev_ai.md` §3.

---

## Without the tool

- **GitHub:** push the blueprint as a private repo → **Settings → Template repository** → each project starts with **Use this template**. Then delete `tools/`, `BLUEPRINT_SETUP.md`, `LICENSE` and the unused presets in the new repo, and follow steps 2–5 above (use the prompt from `tools/blueprint.py` → `_first_chat_prompt` as a model).
- **By hand:** copy all files except `tools/`, `BLUEPRINT_SETUP.md`, `LICENSE`, including the hidden `.cursor/` and `.github/` folders.

---

## Tool reference — `tools/blueprint.py`

| Command | Does |
| :--- | :--- |
| `python tools\blueprint.py new` | Asks the questions, creates the project |
| `python tools\blueprint.py new --target <folder> --name "<Name>" --preset <preset> --about "<1-3 sentences>"` | Same without questions (`--shell`, `--python 3.13`, `--no-git` optional) |
| `python tools\blueprint.py check <folder>` | Lists placeholders left in the project's docs; exit code 1 if any |

It fills only mechanical values (`<Project Name>`, `<project-name>`, `<package>`, `<app>`, `<App Name>`, shell, Python version). Everything that needs judgment stays for the AI.

---

## Files

| File | Purpose | Loaded by AI |
| :--- | :--- | :--- |
| `AGENTS.md` | Rules, stack, commands, module boundaries, platform constraints, ADR index, doc ownership, Pitfalls | Every session |
| `docs/session_handoff.md` | Current state pointer (≤ 120 lines) | Every session |
| `docs/architecture.md` | Decisions with Status | When touching covered files |
| `TODO.md` | Roadmap + open bugs | When planning |
| `docs/dev_ai.md` | Session reset, model switching, prompts | When switching chats/models |
| `CHANGELOG.md`, `README.md` | History and human setup | No (search on demand) |
| `CLAUDE.md`, `GEMINI.md` | Auto-load AGENTS + handoff in Claude Code / Gemini CLI (`@` imports) | Automatic |
| `.cursor/rules/core.mdc`, `.github/copilot-instructions.md` | Same pointer for Cursor / Copilot | Automatic |
| `presets/*.md` | Stack-specific values, starter ADRs, Pitfalls — used once at setup, then deleted | Setup only |

## Presets

| Preset | Stack | Source project |
| :--- | :--- | :--- |
| `presets/js-webextension.md` | JS browser extension — MV3 (Chrome, Edge, Safari) + Firefox MV2, webpack, Jest | vi-safety-extension |
| `presets/python-uv-desktop.md` | Python desktop app — uv, Pydantic v2, Tkinter/ttk MVVM, pytest, mypy strict, PyInstaller | DSClinic |

New preset: copy the blocks of an existing one (`→ AGENTS.md §1`, `§2`, `§2b`, `§3`, `§5`, starter ADRs, README prerequisites) and fill them from a project whose docs already work. Improve a preset when a project adds a Pitfall that applies to the whole stack.
