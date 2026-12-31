"""Words and counts that report.html and handoff.md share, so the two never disagree."""

from __future__ import annotations

from collections import defaultdict

from vibexray.model import CATEGORIES, Finding, ScanResult
from vibexray.rules.base import hide

LABEL_NAMES = {"keep": "Keep", "rewrite": "Rewrite", "throwaway": "Throw away", "check": "Check"}
LABEL_MEANING = {
    "keep": "No change suggested by these checks. Verify the behavior before relying on it.",
    "rewrite": "The idea is real, but the code is not ready. Your engineer rebuilds it.",
    "throwaway": "Demo only. It shows sample data or fakes an action. Remove it before launch.",
    "check": "vibexray is not sure about these. A person must look at each one.",
}
APP_STATES = {
    "ran": "The app ran.",
    "could_not_boot": "The app did not start.",
    "not_attempted": "The app did not run.",
}
SOURCE_NAMES = {"claude-code": "Claude Code", "codex": "Codex"}
SEVERITY_RANK = {"high": 0, "medium": 1, "low": 2}


def plural(n: int, one: str, many: str | None = None) -> str:
    return f"{n:,} {one if n == 1 else many or one + 's'}"


def hide_secrets(text: str) -> str:
    # Rules redact snippets already. This second pass covers every other string.
    return hide(text)


def app_line(result: ScanResult) -> str:
    run = APP_STATES.get(result.app_run.state, "The app did not run.")
    return f"{run} {result.app_run.reason}".strip()


def parts_with(result: ScanResult, fake: bool) -> int:
    return len({f.file for f in result.findings if (f.group == "fake") == fake})


def headline(result: ScanResult) -> str:
    app = result.app_name
    if result.files_scanned == 0:
        return f"vibexray found no app code in {app}."
    fake, risky = parts_with(result, True), parts_with(result, False)
    if not fake and not risky:
        return f"No findings in this scan of {app}."
    if not fake:
        return f"{plural(risky, 'part')} of {app} can break. vibexray found no fake parts."
    first = f"{plural(fake, 'part')} of {app} {'is' if fake == 1 else 'are'} fake."
    if not risky:
        return f"{first} No other risks surfaced in this scan."
    return f"{first} {risky:,} can break."


def chat_source(source: str) -> str:
    names = [SOURCE_NAMES.get(s, s) for s in source.split("+") if s and s != "none"]
    return " and ".join(names)


def by_group(result: ScanResult, group: str) -> list[Finding]:
    return [f for f in result.findings if f.group == group]


def found_by(f: Finding) -> str:
    if f.source != "review":
        return "Found by a rule"
    if f.verified:
        return "Found by AI review, line checked"
    return "Found by AI review, line not checked"


def scope(r: ScanResult) -> str:
    review = "Rules only" if r.review_summary is None else "Rules + imported review"
    run = r.app_run
    app = {
        "ran": plural(len(run.pages), "page") + " visited",
        "could_not_boot": "App start failed",
    }.get(run.state, "App skipped")
    history = "Chat skipped" if r.history.note.startswith("Skipped") else "No chat found"
    if r.history.prompts:
        history = plural(len(r.history.prompts), "prompt")
    return f"{review} · {app} · {history}"


def coverage(r: ScanResult) -> list[str]:
    rows = []
    if r.source_digest:
        rows.append(
            f"Source snapshot {r.source_digest[:12]} covers the paths and text of {plural(r.files_scanned, 'file')}."
        )
    if (s := r.review_summary) is not None:
        rows.append(
            f"Review entries received {s['total']}, kept {s['kept']}, dropped {s['dropped']}, "
            f"duplicates {s['duplicates']}, rule findings removed {s['rejected']}. "
            "A matching quote confirms the citation. Check the conclusion yourself."
        )
    else:
        rows.append("No AI review imported. Pattern rules miss problems that require context.")
    if r.skipped:
        counts = ", ".join(
            f"{k.replace('_', ' ')} {n:,}" for k, n in sorted(r.skipped.items()) if n
        )
        if counts:
            rows.append(
                f"Skipped entries include {counts}. Counts exclude the contents of skipped folders."
            )
    rows.append("Check the main user journey and the saved result before release.")
    return rows


def manifest_detail(item: dict) -> str:
    details = []
    for field, label in (("stack", "Stack"), ("scripts", "Scripts"), ("tests", "Test tools")):
        if item[field]:
            details.append(f"{label} · {', '.join(item[field])}")
    return " / ".join(details) or "No recognized framework, script or test tool."


def priorities(r: ScanResult) -> list[Finding]:
    return sorted(r.findings, key=lambda f: SEVERITY_RANK[f.severity])[:3]


def verify_step(f: Finding) -> str:
    if f.rule_id == "mock-model-provider":
        return "Confirm which model runs outside the demo and check a real response."
    return {
        "mock_data": "Trace a real record to its source and check the empty state.",
        "ai_fake_tool": "Compare the tool result with a known record in the source system.",
        "fake_action": "Confirm the change persists after a reload and that a failed save shows an error.",
        "hardcoded_config": "Confirm the intended value with the PM and test both sides of the boundary.",
        "ai_no_human_review": "Confirm a cancelled request leaves the record unchanged.",
    }.get(
        f.category,
        "Review the cited path with its owner and add a regression test for the expected behavior.",
    )


def cards(findings: list[Finding]) -> list[list[Finding]]:
    """One card per rule, message, and source, worst first, then the most places first."""
    grouped: dict[tuple[str, ...], list[Finding]] = defaultdict(list)
    for f in findings:
        grouped[(f.rule_id, f.category, f.severity, f.pm_text, found_by(f))].append(f)
    return sorted(
        grouped.values(),
        key=lambda fs: (SEVERITY_RANK.get(fs[0].severity, 3), -len(fs), fs[0].pm_text),
    )


def category_name(f: Finding) -> str:
    return CATEGORIES[f.category][0]
