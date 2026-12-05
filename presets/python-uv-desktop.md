# Preset — Python Desktop App (uv + Tkinter/ttk MVVM + PyInstaller)

> Derived from `DSClinic` (Aug–Oct 2026, v2.5–v2.15), where these rules were tested in practice.
> **Use:** during setup, copy each block below into the named place, replace `<…>`, drop what the project does not use (no GUI → drop the MVVM/Tkinter parts; no `.exe` → drop PyInstaller). Delete the `presets/` folder afterwards.

---

## → `AGENTS.md` §1 Project Identity & Stack

- **Stack:** Python `<3.12>` (`requires-python = ">=<3.12>,<<3.13>"`), `uv` + `pyproject.toml` + committed `uv.lock`, Pydantic v2, Tkinter/ttk, pytest + pytest-mock, mypy `--strict`, autopep8 (PEP 8), PyInstaller.
- **Shell:** `<Windows cmd.exe | bash>` — single-line commands.
- **Verification commands:**
  - Setup: `uv sync --group dev` (all extras: `uv sync --group dev --extra <extra> …`)
  - Run: `uv run python src/<package>/<app>.py`
  - Test: `uv run pytest -rxXs`
  - Coverage: `uv run pytest --cov=src`
  - Types: `uv run mypy src`
  - Build: `uv run pyinstaller --noconfirm --onefile --windowed --name "<App Name>" --paths "src" --copy-metadata <package> src/<package>/<app>.py`
- **Code style:** PEP 8; `snake_case` with descriptive (slightly longer) names; `_leading_underscore` for private functions, methods and attributes; full type hints.

---

## → `AGENTS.md` §2 Module Boundaries

```text
<project-root>/
├── src/
│   ├── models/              # Pydantic v2 models, settings, keyring wrapper. No tkinter, no I/O beyond config files.
│   ├── <core>.py | core/    # Business logic / orchestration. No tkinter.
│   ├── providers/ | services/  # External APIs and SDKs behind one interface; optional SDKs imported lazily.
│   ├── db/                  # Local persistence (e.g., JSON collections).
│   ├── <package>_gui/       # *_view.py (Views) + *_view_models.py (ViewModels), widgets/
│   └── assets/              # icons
├── resources/               # locale/, fonts/ — bundled with the executable
├── tests/                   # conftest.py + test_*.py; tests/data/ synthetic fixtures only
├── pyproject.toml           # single source: metadata, version, deps, tool config
├── uv.lock                  # committed
└── docs/
```

- **Views** (`*_view.py`): layout, styling, event bindings only. `ttk` widgets, subclassed (`class ReportView(ttk.Frame)`); documented `tk` exceptions only: `tk.Canvas`, `scrolledtext.ScrolledText`, `tk.*Var`.
- **ViewModels** (`*_view_models.py`): state as `tk.StringVar` / `IntVar` / `BooleanVar`; own background-task lifecycles. Never import widgets, never open dialogs (`filedialog`, `messagebox`) — delegate to the View (callback or prepare/execute). Only Tk coupling: an injected `schedule_poll_fn` / `root.after`.
- **Models / core / providers:** no tkinter imports; testable without a GUI.

---

## → `AGENTS.md` §2b Platform Constraints

- **Tkinter is not thread-safe:** long work (AI calls, OCR, PDF, file processing) runs in `threading.Thread`; workers only put typed progress events (`running`, `progress`, `finished`, `failed`, `canceled`) into a `queue.Queue`; the main thread polls with `root.after(ms, …)`. Workers never touch widgets or call `event_generate()`.
- **Heavy libraries in a separate process** (`multiprocessing`) so the UI process stays small; check the child is alive while waiting, and stop it in `finally` (sentinel → join with timeout → `terminate()`).
- **Frozen vs. script paths:** resolve the app root from the executable when frozen (`sys.frozen`), from the source file otherwise — never from `sys.argv[0]`.
- **PyInstaller:** pass `--copy-metadata <package>` when the app reads its name/version via `importlib.metadata`; run `uv sync` with all extras before building so every optional SDK is bundled.
- **Secrets:** API keys only in the OS keyring (`keyring`), never in files or code.
- **Windows:** `os.listdir` order is not numeric — sort generated page/file names explicitly.

---

## → `AGENTS.md` §3 Quality Gates (stack-specific lines)

- Known bug: `@pytest.mark.xfail(strict=True, raises=<ExpectedException>, reason="B-xx: <cause>")` with the correct expectation; `raises=` names the exception the bug actually produces. Remove the marker in the fixing commit (strict XPASS fails the run).
- Tests use production builders (e.g., `build_<thing>()`), never test-local copies of configuration — otherwise a production fix cannot flip the xfail.
- `[tool.pytest.ini_options] pythonpath = ["src"]`; autouse fixture swaps the keyring backend for an in-memory one; databases and settings in `tmp_path`; synthetic fixtures only (no real personal data).
- Optional SDKs: `pytest.importorskip("<sdk>")`; `conftest.py` never imports an optional SDK; the core suite passes with `uv sync --group dev` alone.
- No bare `except:`; `mypy --strict` clean.
- Code that needs a real GUI or device gets a **manual check** in `TODO.md`.

---

## → `AGENTS.md` §5 Pitfalls (starter lines)

- With `src/__init__.py`, set `mypy_path = "src"` and `explicit_package_bases = true` — otherwise every cross-module import resolves to `Any` and `--strict` checks nothing (2026-10-11).
- Build with `--copy-metadata <package>` — without it the `.exe` shows a stale fallback version (2026-10-04).
- Declare every runtime dependency in `pyproject.toml` (incl. ML models installed from URLs) — an exact `uv sync` removes anything installed by hand (2026-10-04).
- Derive prompt/JSON schemas from the Pydantic model — a hand-written copy drifted and produced empty results (2026-10-04).
- Stop worker processes in `finally` — every failed run left one more process alive (2026-10-11).
- An invalid value in a user settings file must fall back to the lower layer with a warning — a single bad value stopped the app from starting (2026-10-08).

---

## → `docs/architecture.md` starter ADRs

Replace AD-01 … AD-04 of the template with these; set every Status to `Not implemented` until the code exists.

**AD-01: `pyproject.toml` + `uv` Toolchain** — `pyproject.toml` is the single source for metadata, version, dependencies (runtime, `[dependency-groups] dev`, optional extras) and tool config (`[tool.mypy]`, `[tool.pytest.ini_options]`, `[tool.autopep8]`); `uv.lock` committed; the app reads name/version via `importlib.metadata`.

**AD-02: Strict MVVM** — Views / ViewModels / Models as in `AGENTS.md` §2; ViewModels never import widgets or open dialogs.

**AD-03: Threading & Queue-Based UI Sync** — workers → `queue.Queue` → `root.after` polling; heavy libraries in a child process with a guaranteed stop.

**AD-04: Configuration Layering** — `<config.json>` (distributor defaults, read-only) → `<settings.json>` (user choices, written by Settings); user choice wins for preferences, config wins for config-only keys; invalid values fall back with a warning.

**AD-05: Credentials in the OS Keyring** — `get_credential()` / `set_credential()` / `delete_credential()` only; nothing secret on disk or in the repo.

**AD-06: Error Isolation (no crash, no freeze)** — no bare `except`; every worker failure becomes a `failed` event with a user-readable message; the UI loop never dies.

**AD-07: Test Suite Conventions** — `pythonpath = ["src"]`, in-memory keyring, optional-SDK guards, synchronous tests only, strict xfail for known bugs, production builders in tests.

**AD-08: Desktop Distribution (PyInstaller)** — single `.exe`; `--copy-metadata`; resources resolved relative to the executable; `<config/brand files>` shipped next to it.

---

## → `README.md` Prerequisites & VS Code

| Tool | Version | Notes |
| :--- | :--- | :--- |
| Python | `<3.12>` | exact range in `requires-python` |
| uv | current | creates `.venv` from `uv.lock` |
| OS | `<Windows 10/11>` | primary target |

VS Code (`.vscode/settings.json`): `"autopep8.interpreter": ["${workspaceFolder}/.venv/Scripts/python.exe"]` (Windows) or `.venv/bin/python` (Unix).
