"""Find the prototype's own source files and detect its stack."""

from __future__ import annotations

import json
import os
import stat
from dataclasses import dataclass
from pathlib import Path

SKIP_DIRS = {
    ".git",
    "node_modules",
    ".next",
    ".nuxt",
    ".svelte-kit",
    ".vercel",
    ".turbo",
    ".cache",
    "dist",
    "build",
    "out",
    "coverage",
    ".venv",
    "venv",
    "__pycache__",
    ".pytest_cache",
    ".ruff_cache",
    ".idea",
    ".vscode",
    "vibexray-report",
    ".expo",
    "ios",
    "android",
}
TEXT_SUFFIXES = {
    ".ts",
    ".tsx",
    ".js",
    ".jsx",
    ".mjs",
    ".cjs",
    ".vue",
    ".svelte",
    ".astro",
    ".py",
    ".sql",
    ".json",
    ".toml",
    ".yaml",
    ".yml",
    ".html",
    ".md",
    ".mdx",
    ".prisma",
    ".env",
    ".example",
    ".local",
    ".sample",
    ".rules",
}
# Files with no useful suffix that still carry risk signals.
TEXT_NAMES = {".gitignore", "Dockerfile", "vercel.json", "netlify.toml", "requirements.txt"}
SKIP_FILES = {
    "package-lock.json",
    "pnpm-lock.yaml",
    "yarn.lock",
    "bun.lockb",
    "bun.lock",
    "uv.lock",
    "poetry.lock",
    "Cargo.lock",
}
MAX_BYTES = 400_000
# A project-scope install of this skill carries a copy of vibexray. It is not the PM's code.
SELF_DIRS = {".claude/skills/vibexray", ".agents/skills/vibexray"}


def split_lines(text: str) -> list[str]:
    """Split on "\n" only, the way editors and rules.util.line_of count lines.

    str.splitlines() also breaks on form feeds, "\u2028", and lone "\r", so its line
    numbers drift from the ones the rules report.
    """
    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    return [line[:-1] if line.endswith("\r") else line for line in lines]


@dataclass
class SourceFile:
    path: str
    text: str

    @property
    def lines(self) -> list[str]:
        return split_lines(self.text)

    @property
    def suffix(self) -> str:
        return Path(self.path).suffix.lower()


def _is_text_candidate(path: Path) -> bool:
    name = path.name
    if name in SKIP_FILES:
        return False
    if name.startswith(".env") or name in TEXT_NAMES:
        return True
    return path.suffix.lower() in TEXT_SUFFIXES


def collect_files(
    root: Path,
    *,
    exclude: Path | None = None,
    skipped: dict[str, int] | None = None,
) -> list[SourceFile]:
    """Read candidate files and optionally count the entries skipped for each reason.

    A pruned directory counts once. Its contents are never visited or counted.
    The exclusion applies only to a directory below the scan root.
    """
    root = root.absolute()
    exclude = exclude.absolute() if exclude is not None else None
    files: list[SourceFile] = []

    def count(reason: str) -> None:
        if skipped is not None:
            skipped[reason] = skipped.get(reason, 0) + 1

    def walk_error(_: OSError) -> None:
        count("unreadable_directories")

    if root.is_symlink():
        count("symlinks")
        return files
    for current, dirs, names in os.walk(root, onerror=walk_error, followlinks=False):
        parent = Path(current)
        # A previous custom --out may live beside today's output.
        if parent != root and {"vibexray.json", "report.html", "handoff.md"}.issubset(names):
            dirs.clear()
            count("excluded_directories")
            continue
        descend = []
        for name in sorted(dirs):
            path = parent / name
            if path.is_symlink():
                count("symlinks")
            elif (
                path == exclude
                or name in SKIP_DIRS
                or path.relative_to(root).as_posix() in SELF_DIRS
            ):
                count("excluded_directories")
            else:
                descend.append(name)
        dirs[:] = descend
        for name in sorted(names):
            path = parent / name
            if path.is_symlink():
                count("symlinks")
                continue
            if not _is_text_candidate(path):
                count("unsupported_files")
                continue
            try:
                info = path.stat()
                if not stat.S_ISREG(info.st_mode):
                    count("unsupported_files")
                    continue
                if info.st_size > MAX_BYTES:
                    count("oversize_files")
                    continue
                text = path.read_text(encoding="utf-8")
            except (OSError, UnicodeDecodeError):
                count("unreadable_files")
                continue
            files.append(SourceFile(path=path.relative_to(root).as_posix(), text=text))
    return sorted(files, key=lambda src: Path(src.path))


def _package_deps(files: list[SourceFile]) -> dict[str, str]:
    pkg = next((src for src in files if src.path == "package.json"), None)
    if pkg is None:
        return {}
    try:
        data = json.loads(pkg.text)
    except ValueError:
        return {}
    if not isinstance(data, dict):
        return {}
    deps: dict[str, str] = {}
    for key in ("dependencies", "devDependencies"):
        section = data.get(key)
        if isinstance(section, dict):
            deps.update(section)
    return deps


STACK_MARKERS = [
    ("next", "Next.js"),
    ("vite", "Vite"),
    ("react", "React"),
    ("vue", "Vue"),
    ("svelte", "Svelte"),
    ("@supabase/supabase-js", "Supabase"),
    ("firebase", "Firebase"),
    ("@prisma/client", "Prisma"),
    ("ai", "Vercel AI SDK"),
    ("openai", "OpenAI SDK"),
    ("@anthropic-ai/sdk", "Anthropic SDK"),
    ("langchain", "LangChain"),
    ("@langchain/core", "LangChain"),
    ("lovable-tagger", "Lovable"),
]


def detect_stack(root: Path, files: list[SourceFile]) -> list[str]:
    deps = _package_deps(files)
    stack: list[str] = []
    for dep, label in STACK_MARKERS:
        if dep in deps and label not in stack:
            stack.append(label)
    if any(f.path.endswith(".py") for f in files) and "Python" not in stack:
        stack.append("Python")
    return stack
