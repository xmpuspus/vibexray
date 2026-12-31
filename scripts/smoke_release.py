"""Exercise the installed CLI on the public support bot and its recorded review."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

REVIEW = Path(__file__).resolve().parents[1] / "tests" / "fixtures" / "review"


def smoke(binary: str, version: str) -> None:
    with tempfile.TemporaryDirectory() as directory:

        def run(*args: str, status: int = 0) -> str:
            result = subprocess.run(
                [binary, *args], cwd=directory, capture_output=True, text=True, timeout=60
            )
            if result.returncode != status:
                raise RuntimeError(f"{args[0]} exited {result.returncode}: {result.stderr}")
            return result.stdout

        assert run("--version").strip() == f"vibexray {version}"
        for name in ("rules", "scan", "review", "compare"):
            assert "usage:" in run(name, "--help")
        assert "mock-model-provider" in run("rules")
        app = str(REVIEW / "Snodrod__ai-support-agent")
        before = json.loads(run("scan", app, "--out", "before", "--json"))
        assert before["review_summary"] is None and before["app_run"]["state"] == "not_attempted"
        assert before["history"]["prompts"] == []
        run("scan", app, "--out", "after")
        run("review", "after", "--input", str(REVIEW / "review.json"))
        root = Path(directory) / "after"
        result = json.loads((root / "vibexray.json").read_text(encoding="utf-8"))
        assert result["review_summary"]["kept"] > 0
        assert "Download handoff" in (root / "report.html").read_text(encoding="utf-8")
        assert "## Project setup" in (root / "handoff.md").read_text(encoding="utf-8")
        diff = json.loads(
            run("compare", "before", "after", "--json", "--fail-on-new", "high", status=1)
        )
        assert diff["warnings"] and diff["counts"]["new"] == result["review_summary"]["kept"]
        print(f"vibexray {version} passed the installed CLI checks. {diff['counts']}")


if __name__ == "__main__":
    smoke(str(Path(sys.argv[1]).resolve()), sys.argv[2])
