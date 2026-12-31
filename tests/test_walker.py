import shutil
from pathlib import Path

import pytest
from conftest import corpus_repo

from vibexray.walker import collect_files, detect_stack

FIXTURES = Path(__file__).parent / "fixtures"

# Firebase rules text from https://firebase.google.com/docs/rules/basics (test mode example).
FIRESTORE_TEST_MODE = """rules_version = '2';
service cloud.firestore {
  match /databases/{database}/documents {
    match /{document=**} {
      allow read, write: if true;
    }
  }
}
"""


def test_walker_reads_firebase_rules_and_gitignore(tmp_path):
    (tmp_path / "firestore.rules").write_text(FIRESTORE_TEST_MODE)
    (tmp_path / "storage.rules").write_text(FIRESTORE_TEST_MODE)
    (tmp_path / ".gitignore").write_text("node_modules\n")
    paths = {f.path for f in collect_files(tmp_path)}
    assert {"firestore.rules", "storage.rules", ".gitignore"} <= paths


def test_walker_skips_the_vibexray_skill_installed_in_the_project(tmp_path):
    # A project-scope install puts the skill, and its copy of this package, inside the repo.
    skill = Path(__file__).resolve().parents[1] / "skills" / "vibexray"
    for root in (".claude/skills", ".agents/skills"):
        shutil.copytree(skill, tmp_path / root / "vibexray")
    (tmp_path / ".claude" / "settings.json").write_text("{}\n")
    (tmp_path / "app.ts").write_text("export const a = 1;\n")
    paths = {f.path for f in collect_files(tmp_path)}
    assert paths == {"app.ts", ".claude/settings.json"}


def test_walker_skips_dependencies_and_lockfiles(tmp_path):
    (tmp_path / "node_modules" / "pkg").mkdir(parents=True)
    (tmp_path / "node_modules" / "pkg" / "index.js").write_text("module.exports = 1;\n")
    (tmp_path / "package-lock.json").write_text("{}\n")
    (tmp_path / "app.ts").write_text("export const a = 1;\n")
    paths = {f.path for f in collect_files(tmp_path)}
    assert paths == {"app.ts"}


def test_skip_counts_describe_only_entries_the_walker_reaches(tmp_path):
    source = FIXTURES / "ai-customer-support-agent" / "package.json"
    app = tmp_path / "app"
    out = app / "notes" / "handoff"
    out.mkdir(parents=True)
    deps = app / "node_modules" / "nested"
    deps.mkdir(parents=True)
    shutil.copyfile(source, app / "package.json")
    shutil.copyfile(source, out / "vibexray.json")
    shutil.copyfile(source, deps / "package.json")
    shutil.copyfile(FIXTURES / "screens" / "07-chat.png", app / "screen.png")
    shutil.copyfile(FIXTURES / "screens" / "07-chat.png", app / "unreadable.json")
    skipped = {}

    files = collect_files(app, exclude=out, skipped=skipped)

    assert [src.path for src in files] == ["package.json"]
    assert "Next.js" in detect_stack(app, files)
    assert skipped == {
        "excluded_directories": 2,
        "unreadable_files": 1,
        "unsupported_files": 1,
    }


def test_walker_skips_linked_files_and_directories(tmp_path):
    source = FIXTURES / "ai-customer-support-agent"
    app = tmp_path / "app"
    app.mkdir()
    try:
        (app / "package.json").symlink_to(source / "package.json")
        (app / "linked-app").symlink_to(source, target_is_directory=True)
    except (OSError, NotImplementedError):
        pytest.skip("creating symlinks needs permission on this host")
    skipped = {}

    files = collect_files(app, skipped=skipped)

    assert files == []
    assert detect_stack(app, files) == []
    assert skipped == {"symlinks": 2}


@pytest.mark.corpus
def test_walker_reads_python_requirements():
    repo = corpus_repo("solusops__MyGPU")
    files = collect_files(repo)
    requirements = next(src for src in files if src.path == "requirements.txt")
    assert requirements.text == (repo / "requirements.txt").read_text()


@pytest.mark.corpus
def test_walker_counts_oversize_candidates():
    repo = corpus_repo("workfamilai")
    skipped = {}
    files = collect_files(repo, skipped=skipped)

    assert skipped["oversize_files"] >= 1
    assert (repo / "src/integrations/supabase/types.ts").is_file()
    assert "src/integrations/supabase/types.ts" not in {src.path for src in files}


def test_line_numbers_and_snippets_agree_after_a_form_feed(tmp_path):
    # Python's splitlines() also breaks on form feeds and  . The rules count "\n" only.
    from vibexray.rules import run_rules

    (tmp_path / "api.ts").write_text(
        "const a = 1;\x0c\nexport const load = () => fetch('http://localhost:3000/api/orders');\n"
        "const b = 2;\n"
    )
    hits = [f for f in run_rules(collect_files(tmp_path)) if "localhost" in f.rule_id]
    assert hits, "the localhost rule found nothing"
    for f in hits:
        assert "localhost" in f.snippet, (f.line, f.snippet)
