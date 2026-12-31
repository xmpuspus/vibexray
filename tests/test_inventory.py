from pathlib import Path

import pytest
from conftest import corpus_repo

from vibexray.inventory import build_inventory
from vibexray.walker import SourceFile, collect_files

FIXTURE = Path(__file__).parent / "fixtures" / "ai-customer-support-agent"


def test_inventory_reports_declarations_without_script_commands():
    [entry] = build_inventory(collect_files(FIXTURE))
    assert entry["file"] == "package.json"
    assert entry["line"] == 1
    assert {"Next.js", "React", "Drizzle ORM"} <= set(entry["stack"])
    assert {"dev", "build", "lint", "test", "db:migrate"} <= set(entry["scripts"])
    assert "next dev" not in entry["scripts"]
    assert "db:studio" not in entry["scripts"]
    assert entry["tests"] == ["Vitest"]


@pytest.mark.corpus
def test_inventory_distinguishes_nested_manifests():
    result = build_inventory(collect_files(corpus_repo("SliceIQ")))
    assert [entry["file"] for entry in result] == [
        "backend/package.json",
        "frontend/package.json",
    ]
    api, web = result
    assert "Express" in api["stack"]
    assert "test:e2e" in api["scripts"]
    assert {"React", "Vite"} <= set(web["stack"])
    assert web["tests"] == []


@pytest.mark.corpus
def test_inventory_reads_python_project_metadata():
    root = corpus_repo("harshadasari__ai-customer-support-agent")
    entry = next(
        entry
        for entry in build_inventory(collect_files(root))
        if entry["file"] == "backend/pyproject.toml"
    )
    assert {"Python", "FastAPI", "LangGraph"} <= set(entry["stack"])
    assert entry["tests"] == ["pytest"]


@pytest.mark.corpus
def test_inventory_reads_real_python_requirements():
    root = corpus_repo("gpt-realtime-2-customer-support-voice-agent")
    path = "services/api/requirements.txt"
    files = [SourceFile(path, (root / path).read_text(encoding="utf-8"))]
    [entry] = build_inventory(files)
    assert entry["file"] == path
    assert entry["stack"][:2] == ["Python", "FastAPI"]
    assert entry["tests"] == ["pytest"]
    assert entry["scripts"] == []
