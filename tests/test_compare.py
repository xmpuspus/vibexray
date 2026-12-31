import argparse
import json
from copy import deepcopy
from pathlib import Path

import pytest

from vibexray.compare import register_compare

FIXTURE = Path(__file__).parent / "fixtures" / "ai-customer-support-agent"


def _compare(*args: str | Path) -> int:
    parser = argparse.ArgumentParser()
    register_compare(parser.add_subparsers(required=True))
    options = parser.parse_args(["compare", *(str(arg) for arg in args)])
    return options.func(options)


@pytest.fixture
def report(cli, tmp_path):
    out = tmp_path / "before"
    result = cli("scan", str(FIXTURE), "--out", str(out), "--no-run", "--no-history")
    assert result.returncode == 0, result.stderr
    return out, json.loads((out / "vibexray.json").read_text())


def _write(path, data):
    path.write_text(json.dumps(data), encoding="utf-8")
    return path


def test_compare_accepts_a_directory_and_a_report_file(report, tmp_path, capsys):
    before, data = report
    after = deepcopy(data)
    finding = after["findings"][0]
    finding["line"] += 9
    finding["snippet"] = "\n  " + finding["snippet"].replace(" ", "    ") + "\t"
    rc = _compare(before, _write(tmp_path / "after.json", after), "--json", "--fail-on-new", "low")
    assert rc == 0
    output = capsys.readouterr().out
    comparison = json.loads(output)
    assert comparison["counts"] == {
        "new": 0,
        "changed_priority": 0,
        "no_longer_observed": 0,
        "recurring": len(data["findings"]),
    }
    match = next(
        row
        for row in comparison["recurring"]
        if row["after"]["file"] == finding["file"] and row["after"]["line"] == finding["line"]
    )
    assert match["before"]["line"] == finding["line"] - 9
    assert set(match["after"]) == {"file", "line", "rule_id", "category", "source", "severity"}
    assert comparison["warnings"] == []
    assert data["target"] not in output


def test_compare_pairs_repeated_evidence_by_priority_before_marking_changes(
    report, tmp_path, capsys
):
    _, data = report
    finding = data["findings"][0]
    old = [dict(finding, line=3, severity="medium"), dict(finding, line=13, severity="high")]
    new = [
        dict(finding, line=4, severity="high"),
        dict(finding, line=12, severity="low"),
        dict(finding, line=20, severity="low"),
    ]
    before = _write(tmp_path / "old.json", dict(data, findings=old))
    after = _write(tmp_path / "new.json", dict(data, findings=new))
    assert _compare(before, after, "--json", "--fail-on-new", "medium") == 0
    comparison = json.loads(capsys.readouterr().out)
    assert comparison["counts"] == {
        "new": 1,
        "changed_priority": 1,
        "no_longer_observed": 0,
        "recurring": 1,
    }
    assert comparison["recurring"][0]["before"]["line"] == 13
    assert comparison["recurring"][0]["after"]["line"] == 4
    assert comparison["changed_priority"][0]["before"]["severity"] == "medium"
    assert comparison["changed_priority"][0]["after"]["severity"] == "low"
    assert comparison["new"][0]["line"] == 20
    assert _compare(before, after, "--fail-on-new", "low") == 1
    output = capsys.readouterr().out
    assert f"{finding['file']}:20  low" in output
    assert "medium -> low" in output


def test_compare_keeps_origins_distinct_and_flags_different_coverage(report, tmp_path, capsys):
    _, data = report
    finding = data["findings"][0]
    before = _write(tmp_path / "old.json", dict(data, findings=[finding], review_summary=None))
    after = _write(
        tmp_path / "new.json",
        dict(
            data,
            files_scanned=data["files_scanned"] + 1,
            app_run={"state": "ran"},
            review_summary={},
            findings=[dict(finding, source="review", quote=finding["snippet"])],
        ),
    )
    assert _compare(before, after, "--json") == 0
    output = json.loads(capsys.readouterr().out)
    assert output["new"][0]["source"] == "review"
    assert output["no_longer_observed"][0]["source"] == "rule"
    assert output["counts"]["recurring"] == 0
    assert any("AI review coverage" in warning for warning in output["warnings"])
    assert any("App run coverage" in warning for warning in output["warnings"])
    assert any("numbers of files" in warning for warning in output["warnings"])


def test_compare_retains_the_unchanged_occurrence_and_uses_review_quote(report, tmp_path, capsys):
    _, data = report
    finding = data["findings"][0]
    quote = finding["snippet"].strip().splitlines()[0]
    kept = dict(finding, line=13, source="review", quote=quote)
    before = _write(tmp_path / "old.json", dict(data, findings=[dict(kept, line=3), kept]))
    after = _write(tmp_path / "new.json", dict(data, findings=[dict(kept, snippet=quote)]))
    assert _compare(before, after, "--json") == 0
    output = json.loads(capsys.readouterr().out)
    assert output["no_longer_observed"][0]["line"] == 3
    assert output["recurring"][0]["before"]["line"] == 13
    assert output["recurring"][0]["after"]["line"] == 13


@pytest.mark.parametrize(
    ("bad", "message"),
    [
        ("{", "not valid JSON"),
        ("[]", "findings list"),
        ('{"findings":[{"file":"/private/data.ts"}]}', "relative source file"),
        ('{"findings":[{"file":"src/example.ts","line":true}]}', "positive line number"),
    ],
)
def test_compare_reports_invalid_input_without_echoing_its_contents(
    report, tmp_path, capsys, bad, message
):
    before, _ = report
    path = tmp_path / "bad.json"
    path.write_text(bad, encoding="utf-8")
    assert _compare(before, path, "--json") == 2
    output = capsys.readouterr()
    assert output.out == ""
    assert "AFTER" in output.err
    assert message in output.err
    assert "/private/data.ts" not in output.err
