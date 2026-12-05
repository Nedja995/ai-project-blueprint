"""Blueprint helper: create a new project from this blueprint, or check one.

Usage (from the blueprint folder):
    python tools/blueprint.py new              # asks the questions
    python tools/blueprint.py new --target D:\\Projects\\recipe-box --name "Recipe Box" --preset python-uv-desktop --about "..."
    python tools/blueprint.py check D:\\Projects\\recipe-box

`new` does only the mechanical part: copy the blueprint, fill project name /
folder / package / shell, keep the chosen preset, `git init`, and print the
prompt for the first AI chat. The AI fills the rest (modules, ADRs).
`check` lists every <placeholder> still left in a project's docs.

Python 3.10+ standard library only.
"""

import argparse
import datetime
import platform
import re
import shutil
import subprocess
import sys
import unicodedata
from dataclasses import dataclass
from pathlib import Path

_BLUEPRINT_ROOT = Path(__file__).resolve().parent.parent
_PRESETS_DIR = _BLUEPRINT_ROOT / "presets"
# Blueprint-only files and folders, plus tool/editor caches, that never go into a new project.
_EXCLUDED_NAMES = {
    ".git", ".gitignore", "tools", "presets", "BLUEPRINT_SETUP.md", "LICENSE",
    "__pycache__", ".mypy_cache", ".pytest_cache", ".ruff_cache", ".venv", ".vscode", ".idea", "node_modules",
}
_TEXT_SUFFIXES = {".md", ".mdc"}
_PLACEHOLDER_PATTERN = re.compile(r"<(?!!--)[^<>\n`|]{2,80}>")
_SHELL_PLACEHOLDERS = ("<e.g., Windows cmd.exe | Linux bash>", "<Windows cmd.exe | bash>")
# Parts of format descriptions in the rules (bug-test names, Pitfall lines, ADR Status) — not left-over work.
_FORMAT_PLACEHOLDERS = {
    "<ExpectedException>", "<cause>", "<short desc>", "<desc>",
    "<imperative rule>", "<root cause>", "<what is missing>", "<missing part>",
}


@dataclass(frozen=True)
class ProjectAnswers:
    """Values the user gives for a new project."""

    target_dir: Path
    display_name: str
    folder_name: str
    package_name: str
    preset_name: str | None
    shell_name: str
    python_version: str
    about_text: str


def _to_ascii(display_name: str) -> str:
    """'Čoveče, đak' -> 'covece, djak' (drops accents; đ/ß/æ/ø/ł have no decomposition)."""
    special_letters = str.maketrans({"đ": "dj", "Đ": "Dj", "ß": "ss", "æ": "ae", "ø": "o", "ł": "l", "Ł": "L"})
    decomposed = unicodedata.normalize("NFKD", display_name.translate(special_letters))
    return "".join(char for char in decomposed if not unicodedata.combining(char))


def _to_folder_name(display_name: str) -> str:
    """'Čoveče, ne ljuti se' -> 'covece-ne-ljuti-se'."""
    return re.sub(r"[^a-z0-9]+", "-", _to_ascii(display_name).lower()).strip("-")


def _to_package_name(display_name: str) -> str:
    """'Čoveče, ne ljuti se' -> 'covece_ne_ljuti_se' (valid Python package name)."""
    package_name = re.sub(r"[^a-z0-9]+", "_", _to_ascii(display_name).lower()).strip("_")
    return package_name if package_name[:1].isalpha() else f"app_{package_name}"


def _available_presets() -> list[str]:
    return sorted(path.stem for path in _PRESETS_DIR.glob("*.md"))


def _ask(question: str, default: str = "") -> str:
    suffix = f" [{default}]" if default else ""
    answer = input(f"{question}{suffix}: ").strip()
    return answer or default


def _collect_answers(args: argparse.Namespace) -> ProjectAnswers:
    """Use command-line values; ask only for what is missing."""
    presets = _available_presets()
    display_name = args.name or _ask("Project name (e.g. Recipe Box)")
    if not display_name:
        sys.exit("A project name is required.")
    folder_name = _to_folder_name(display_name)

    target_text = args.target or _ask("Folder for the new project", str(Path.cwd().parent / folder_name))
    preset_name = args.preset
    if preset_name is None:
        print("Presets: " + ", ".join(presets + ["none"]))
        preset_name = _ask("Preset", presets[0] if presets else "none")
    if preset_name == "none":
        preset_name = None
    elif preset_name not in presets:
        sys.exit(f"Unknown preset '{preset_name}'. Available: {', '.join(presets)} or none.")

    about_text = args.about or _ask(
        "What does the app do? 1-3 sentences: purpose, main screens or modules, where data is stored"
    )

    default_shell = "Windows cmd.exe" if platform.system() == "Windows" else "bash"
    return ProjectAnswers(
        target_dir=Path(target_text).expanduser().resolve(),
        display_name=display_name,
        folder_name=folder_name,
        package_name=_to_package_name(display_name),
        preset_name=preset_name,
        shell_name=args.shell or default_shell,
        python_version=args.python,
        about_text=about_text or "<describe in 1-3 sentences: purpose, main screens or modules, where data is stored>",
    )


def _copy_blueprint(answers: ProjectAnswers) -> None:
    target_dir = answers.target_dir
    if target_dir.exists() and any(target_dir.iterdir()):
        sys.exit(f"Stopped: {target_dir} exists and is not empty. Choose a new or empty folder.")
    target_dir.mkdir(parents=True, exist_ok=True)

    for source_path in _BLUEPRINT_ROOT.iterdir():
        if source_path.name in _EXCLUDED_NAMES:
            continue
        destination_path = target_dir / source_path.name
        if source_path.is_dir():
            shutil.copytree(source_path, destination_path, ignore=shutil.ignore_patterns(*_EXCLUDED_NAMES))
        else:
            shutil.copy2(source_path, destination_path)

    if answers.preset_name:
        preset_target = target_dir / "presets"
        preset_target.mkdir()
        shutil.copy2(_PRESETS_DIR / f"{answers.preset_name}.md", preset_target)


def _replacements(answers: ProjectAnswers) -> dict[str, str]:
    values = {
        "<Project Name>": answers.display_name,
        "<project-name>": answers.folder_name,
        "<App Name>": answers.display_name,
        "<package>": answers.package_name,
        "<app>": f"{answers.package_name}_app",
    }
    for shell_placeholder in _SHELL_PLACEHOLDERS:
        values[shell_placeholder] = answers.shell_name
    if answers.preset_name and answers.preset_name.startswith("python"):
        major, minor = answers.python_version.split(".")[:2]
        values["<3.12>"] = f"{major}.{minor}"
        values["<3.13>"] = f"{major}.{int(minor) + 1}"
    return values


def _fill_placeholders(answers: ProjectAnswers) -> None:
    replacements = _replacements(answers)
    for file_path in answers.target_dir.rglob("*"):
        if file_path.suffix not in _TEXT_SUFFIXES or ".git" in file_path.parts:
            continue
        text = file_path.read_text(encoding="utf-8")
        for placeholder, value in replacements.items():
            text = text.replace(placeholder, value)
        file_path.write_text(text, encoding="utf-8", newline="\n")


def _git_init(target_dir: Path) -> bool:
    if shutil.which("git") is None:
        return False
    result = subprocess.run(["git", "init", "-q"], cwd=target_dir, check=False)
    return result.returncode == 0


def _first_chat_prompt(answers: ProjectAnswers) -> str:
    preset_part = (
        f"using presets/{answers.preset_name}.md, adapted to this project"
        if answers.preset_name
        else "for this project (stack, versions, shell: <describe>)"
    )
    check_command = f'python "{Path(__file__).resolve()}" check .'
    return (
        "Fill every <placeholder> in AGENTS.md, docs/architecture.md, docs/session_handoff.md, "
        f"TODO.md and README.md {preset_part}. The project: {answers.about_text} "
        "Keep the structure and rules unchanged. Add a .gitignore for the stack. "
        f"Then delete the presets/ folder, run `{check_command}` and report what is left."
    )


def _find_placeholders(project_dir: Path) -> list[tuple[Path, int, str]]:
    found: list[tuple[Path, int, str]] = []
    for file_path in sorted(project_dir.rglob("*")):
        if file_path.suffix not in _TEXT_SUFFIXES or ".git" in file_path.parts:
            continue
        lines = file_path.read_text(encoding="utf-8").splitlines()
        for line_number, line in enumerate(lines, start=1):
            for match in _PLACEHOLDER_PATTERN.finditer(line):
                if match.group(0) not in _FORMAT_PLACEHOLDERS:
                    found.append((file_path.relative_to(project_dir), line_number, match.group(0)))
    return found


def _run_new(args: argparse.Namespace) -> None:
    answers = _collect_answers(args)
    _copy_blueprint(answers)
    _fill_placeholders(answers)
    git_done = not args.no_git and _git_init(answers.target_dir)
    remaining_count = len(_find_placeholders(answers.target_dir))

    print(f"\nCreated {answers.target_dir}")
    print(f"  name: {answers.display_name} | folder: {answers.folder_name} | package: {answers.package_name}")
    print(f"  preset: {answers.preset_name or 'none'} | git: {'initialised' if git_done else 'not initialised'}")
    print(f"  placeholders left for the AI: {remaining_count}")
    print("\nNext: open the folder in VS Code, start an AI chat there, and send:\n")
    print(_first_chat_prompt(answers))
    print(f"\nCreated on {datetime.date.today().isoformat()}. Choose a LICENSE yourself.")


def _run_check(args: argparse.Namespace) -> None:
    project_dir = Path(args.project).expanduser().resolve()
    found = _find_placeholders(project_dir)
    for relative_path, line_number, placeholder in found:
        print(f"{relative_path}:{line_number}: {placeholder}")
    print(f"\n{len(found)} placeholder(s) left in {project_dir}")
    sys.exit(1 if found else 0)


def main() -> None:
    parser = argparse.ArgumentParser(description="Create or check a project made from the AI project blueprint.")
    commands = parser.add_subparsers(dest="command", required=True)

    new_parser = commands.add_parser("new", help="create a new project (asks for missing values)")
    new_parser.add_argument("--target", help="folder for the new project (must be new or empty)")
    new_parser.add_argument("--name", help='display name, e.g. "Recipe Box"')
    new_parser.add_argument("--preset", help="preset file name without .md, or none")
    new_parser.add_argument("--shell", help='e.g. "Windows cmd.exe" or bash')
    new_parser.add_argument("--python", default="3.12", help="Python version for python presets (default 3.12)")
    new_parser.add_argument("--about", help="1-3 sentences: what the app does (goes into the first AI prompt)")
    new_parser.add_argument("--no-git", action="store_true", help="skip git init")
    new_parser.set_defaults(handler=_run_new)

    check_parser = commands.add_parser("check", help="list <placeholders> left in a project's docs")
    check_parser.add_argument("project", help="project folder")
    check_parser.set_defaults(handler=_run_check)

    args = parser.parse_args()
    args.handler(args)


if __name__ == "__main__":
    main()
