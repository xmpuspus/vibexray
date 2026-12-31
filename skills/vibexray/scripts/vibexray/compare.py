"""Compare what two saved scans observed."""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import defaultdict, deque
from dataclasses import asdict, dataclass
from pathlib import Path, PurePosixPath, PureWindowsPath

from vibexray.model import SEVERITIES
from vibexray.rules.base import hide

_PRIORITY = {name: rank for rank, name in enumerate(SEVERITIES)}
_IDENTIFIER = re.compile(r"[a-zA-Z0-9_-]+")


@dataclass(frozen=True)
class FindingRef:
    file: str
    line: int
    rule_id: str
    category: str
    source: str
    severity: str

    def public(self) -> dict:
        return {**asdict(self), "file": hide(self.file)}


def _finding(entry: object) -> tuple[tuple[str, ...], FindingRef]:
    if not isinstance(entry, dict):
        raise ValueError("expected a finding object")
    file, line = entry.get("file"), entry.get("line")
    if not isinstance(file, str) or not file or not file.isprintable():
        raise ValueError("expected a relative source file")
    path = PurePosixPath(file)
    if not path.parts or path.is_absolute() or ".." in path.parts or PureWindowsPath(file).drive:
        raise ValueError("expected a relative source file")
    if "\\" in file or isinstance(line, bool) or not isinstance(line, int) or line < 1:
        raise ValueError("expected a relative source file and positive line number")

    rule_id, category, source = (
        entry.get("rule_id"),
        entry.get("category"),
        entry.get("source", "rule"),
    )
    if not all(
        isinstance(value, str) and _IDENTIFIER.fullmatch(value)
        for value in (rule_id, category, source)
    ):
        raise ValueError("expected a rule, category, and source identifier")
    severity = entry.get("severity")
    if severity not in SEVERITIES:
        raise ValueError("expected high, medium, or low severity")
    quote, snippet = entry.get("quote"), entry.get("snippet")
    if not isinstance(snippet, str) or (quote is not None and not isinstance(quote, str)):
        raise ValueError("expected a code snippet or quote")
    evidence = " ".join(quote.split()) if quote else ""
    evidence = evidence or " ".join(snippet.split())
    file = path.as_posix()
    return (rule_id, category, source, file, evidence), FindingRef(
        file, line, rule_id, category, source, severity
    )


def _load(path: Path, name: str) -> tuple[dict, dict[tuple[str, ...], list[FindingRef]]]:
    try:
        path = path.expanduser()
        if path.is_dir():
            path /= "vibexray.json"
        if not path.is_file():
            raise OSError
        data = json.loads(path.read_text(encoding="utf-8"))
    except (ValueError, RecursionError) as exc:
        raise ValueError(f"{name}: the report is not valid JSON") from exc
    except (OSError, RuntimeError) as exc:
        raise ValueError(f"{name}: could not read the report JSON file") from exc
    if not isinstance(data, dict) or not isinstance(data.get("findings"), list):
        raise ValueError(f"{name}: expected a vibexray report with a findings list")
    groups: dict[tuple[str, ...], list[FindingRef]] = defaultdict(list)
    for index, entry in enumerate(data["findings"], start=1):
        try:
            key, finding = _finding(entry)
        except ValueError as exc:
            raise ValueError(f"{name}, finding {index}: {exc}") from exc
        groups[key].append(finding)
    return data, groups


def _field(report: dict, block: str, field: str) -> object:
    value = report.get(block)
    return value.get(field) if isinstance(value, dict) else None


def _review_state(report: dict) -> str:
    if "review_summary" in report:
        return "imported" if isinstance(report["review_summary"], dict) else "not imported"
    if report.get("rejected") or any(f.get("source") == "review" for f in report["findings"]):
        return "imported"
    return "unrecorded"


def _warnings(before: dict, after: dict) -> list[str]:
    warnings = []
    for key, message in (
        ("target", "The reports were scanned from different target directories."),
        ("version", "The reports were made by different versions of vibexray."),
        ("stack", "The detected stacks differ."),
        ("files_scanned", "The scans read different numbers of files."),
    ):
        if before.get(key) != after.get(key):
            warnings.append(message)
    if _field(before, "app_run", "state") != _field(after, "app_run", "state"):
        warnings.append("App run coverage differs between the reports.")
    if _field(before, "history", "source") != _field(after, "history", "source"):
        warnings.append("Build chat coverage differs between the reports.")
    if _review_state(before) != _review_state(after):
        warnings.append("AI review coverage differs or is unknown for one report.")
    return warnings


def _pair(before: list[FindingRef], after: list[FindingRef]) -> tuple[list, list, list, list]:
    # Pair equal priorities first so reordering repeats cannot create priority changes.
    recurring, old_left, new_left = [], [], []
    for priority in SEVERITIES:
        old = sorted((f for f in before if f.severity == priority), key=lambda f: f.line)
        new = sorted((f for f in after if f.severity == priority), key=lambda f: f.line)
        # When repeated evidence has an unchanged location, preserve that occurrence.
        new_by_line: dict[int, deque[FindingRef]] = defaultdict(deque)
        for f in new:
            new_by_line[f.line].append(f)
        old_unpaired = []
        for f in old:
            same_line = new_by_line.get(f.line)
            if same_line:
                recurring.append((f, same_line.popleft()))
            else:
                old_unpaired.append(f)
        old, new = old_unpaired, [f for at_line in new_by_line.values() for f in at_line]
        paired = min(len(old), len(new))
        recurring.extend(zip(old[:paired], new[:paired], strict=True))
        old_left.extend(old[paired:])
        new_left.extend(new[paired:])
    paired = min(len(old_left), len(new_left))
    changed = list(zip(old_left[:paired], new_left[:paired], strict=True))
    return recurring, changed, old_left[paired:], new_left[paired:]


def _compare(before_path: Path, after_path: Path) -> dict:
    before, old_groups = _load(before_path, "BEFORE")
    after, new_groups = _load(after_path, "AFTER")
    rows: dict[str, list] = {
        "new": [],
        "changed_priority": [],
        "no_longer_observed": [],
        "recurring": [],
    }
    for key in sorted(old_groups.keys() | new_groups.keys()):
        recurring, changed, old_only, new_only = _pair(
            old_groups.get(key, []), new_groups.get(key, [])
        )
        rows["new"].extend(f.public() for f in new_only)
        rows["no_longer_observed"].extend(f.public() for f in old_only)
        for group, pairs in (("recurring", recurring), ("changed_priority", changed)):
            rows[group].extend(
                {"before": old.public(), "after": new.public()} for old, new in pairs
            )
    return {
        "counts": {key: len(value) for key, value in rows.items()},
        **rows,
        "warnings": _warnings(before, after),
    }


def _print_summary(result: dict) -> None:
    print("Findings compared between scans")
    for warning in result["warnings"]:
        print(f"  Warning: {warning}")
    for key, label in (
        ("new", "New"),
        ("changed_priority", "Changed priority"),
        ("no_longer_observed", "No longer observed"),
        ("recurring", "Recurring"),
    ):
        print(f"{label}: {result['counts'][key]}")
        for row in result[key]:
            f = row.get("after", row)
            location = f"{f['file']}:{f['line']}"
            priority = f["severity"]
            if "before" in row:
                old = row["before"]
                if old["line"] != f["line"]:
                    location += f" (before line {old['line']})"
                if old["severity"] != f["severity"]:
                    priority = f"{old['severity']} -> {priority}"
            print(f"  {location}  {priority}  {f['rule_id']} [{f['category']}, {f['source']}]")
    print("No longer observed means the later scan did not report a match.")


def cmd_compare(args: argparse.Namespace) -> int:
    try:
        result = _compare(Path(args.before), Path(args.after))
    except ValueError as exc:
        print(f"vibexray: {exc}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        _print_summary(result)
    threshold = args.fail_on_new
    return int(
        threshold is not None
        and any(_PRIORITY[f["severity"]] <= _PRIORITY[threshold] for f in result["new"])
    )


def register_compare(sub) -> None:
    parser = sub.add_parser("compare", help="Compare findings from two saved scans")
    parser.add_argument("before", help="Earlier report directory or report JSON file")
    parser.add_argument("after", help="Later report directory or report JSON file")
    parser.add_argument("--json", action="store_true", help="Print the comparison as JSON")
    parser.add_argument(
        "--fail-on-new",
        choices=SEVERITIES,
        help="Exit 1 if a new finding meets this severity or higher",
    )
    parser.set_defaults(func=cmd_compare)
