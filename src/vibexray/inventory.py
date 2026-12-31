"""Read project manifests for the static handoff."""

from __future__ import annotations

import json
import re
import tomllib

from vibexray.walker import STACK_MARKERS, SourceFile

MANIFESTS = {"package.json", "pyproject.toml", "requirements.txt"}
SCRIPT_NAMES = (
    "dev",
    "start",
    "preview",
    "build",
    "lint",
    "typecheck",
    "test",
    "test:unit",
    "test:integration",
    "test:e2e",
    "db:migrate",
    "db:seed",
)
JS_STACK = [
    *STACK_MARKERS,
    ("express", "Express"),
    ("fastify", "Fastify"),
    ("@nestjs/core", "NestJS"),
    ("hono", "Hono"),
    ("expo", "Expo"),
    ("@tanstack/react-router", "TanStack Router"),
    ("drizzle-orm", "Drizzle ORM"),
]
JS_TESTS = [
    ("vitest", "Vitest"),
    ("jest", "Jest"),
    ("@playwright/test", "Playwright"),
    ("cypress", "Cypress"),
    ("mocha", "Mocha"),
]
PYTHON_STACK = [
    ("django", "Django"),
    ("fastapi", "FastAPI"),
    ("flask", "Flask"),
    ("streamlit", "Streamlit"),
    ("sqlalchemy", "SQLAlchemy"),
    ("openai", "OpenAI SDK"),
    ("anthropic", "Anthropic SDK"),
    ("langchain", "LangChain"),
    ("langchain-core", "LangChain"),
    ("langgraph", "LangGraph"),
]
PYTHON_TESTS = [("pytest", "pytest"), ("tox", "tox"), ("nox", "nox")]
REQUIREMENT_NAME = re.compile(r"^\s*([A-Za-z0-9][A-Za-z0-9._-]*)(?=$|[\s\[<>=~!;@#])")


def _mapping(value: object) -> dict:
    return value if isinstance(value, dict) else {}


def _script_names(value: object) -> list[str]:
    scripts = _mapping(value)
    return [
        name
        for name in SCRIPT_NAMES
        if isinstance(scripts.get(name), str) and scripts[name].strip()
    ]


def _labels(names: set[str], markers: list[tuple[str, str]]) -> list[str]:
    return list(dict.fromkeys(label for key, label in markers if key in names))


def _npm(text: str) -> tuple[list[str], list[str], list[str]]:
    data = _mapping(json.loads(text))
    names = {
        name
        for key in ("dependencies", "devDependencies", "peerDependencies", "optionalDependencies")
        for name in _mapping(data.get(key))
    }
    return _labels(names, JS_STACK), _script_names(data.get("scripts")), _labels(names, JS_TESTS)


def _requirement_names(lines: object) -> set[str]:
    if not isinstance(lines, list):
        return set()
    return {
        _normalize_name(match.group(1))
        for line in lines
        if isinstance(line, str) and (match := REQUIREMENT_NAME.match(line))
    }


def _normalize_name(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def _pyproject(text: str) -> tuple[list[str], list[str], list[str]]:
    data = tomllib.loads(text)
    project = _mapping(data.get("project"))
    tools = _mapping(data.get("tool"))
    poetry = _mapping(tools.get("poetry"))
    names = _requirement_names(project.get("dependencies"))
    for groups in (project.get("optional-dependencies"), data.get("dependency-groups")):
        for entries in _mapping(groups).values():
            names.update(_requirement_names(entries))
    names.update(_normalize_name(name) for name in _mapping(poetry.get("dependencies")))
    for group in _mapping(poetry.get("group")).values():
        dependencies = _mapping(_mapping(group).get("dependencies"))
        names.update(_normalize_name(name) for name in dependencies)
    return (
        ["Python", *_labels(names, PYTHON_STACK)],
        _script_names(project.get("scripts") or poetry.get("scripts")),
        _labels(names | tools.keys(), PYTHON_TESTS),
    )


def build_inventory(files: list[SourceFile]) -> list[dict]:
    """Return manifest paths and declarations, including manifests in nested projects."""
    inventory = []
    for src in sorted(files, key=lambda f: f.path):
        name = src.path.rsplit("/", 1)[-1]
        if name not in MANIFESTS:
            continue
        lines = src.lines
        line = next(
            (
                i
                for i, text in enumerate(lines, 1)
                if text.strip() and not text.lstrip().startswith("#")
            ),
            None,
        )
        if line is None:
            continue
        try:
            if name == "package.json":
                stack, scripts, tests = _npm(src.text)
            elif name == "pyproject.toml":
                stack, scripts, tests = _pyproject(src.text)
            else:
                names = _requirement_names(lines)
                stack = ["Python", *_labels(names, PYTHON_STACK)]
                scripts = []
                tests = _labels(names, PYTHON_TESTS)
        except (ValueError, RecursionError):
            stack, scripts, tests = [], [], []
        inventory.append(
            {"file": src.path, "line": line, "stack": stack, "scripts": scripts, "tests": tests}
        )
    return inventory
