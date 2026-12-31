"""The engineer's handoff. A coding agent reads it too, so every fact names a file and a line."""

from __future__ import annotations

import re

from vibexray.model import GROUPS, LABELS, Finding, ScanResult
from vibexray.report.common import (
    APP_STATES,
    LABEL_MEANING,
    LABEL_NAMES,
    app_line,
    by_group,
    chat_source,
    coverage,
    found_by,
    hide_secrets,
    manifest_detail,
    plural,
    priorities,
    scope,
    verify_step,
)

GROUP_TITLES = {"fake": "Fake", "security": "Security", "ai": "AI"}
FENCE_LANG = {
    ".ts": "ts",
    ".tsx": "tsx",
    ".js": "js",
    ".jsx": "jsx",
    ".mjs": "js",
    ".cjs": "js",
    ".py": "python",
    ".sql": "sql",
    ".vue": "vue",
    ".svelte": "svelte",
    ".json": "json",
    ".toml": "toml",
    ".yaml": "yaml",
    ".yml": "yaml",
}


def _code(text: str) -> str:
    text = hide_secrets(text)
    ticks = max((len(m) for m in re.findall(r"`+", text)), default=0)
    fence = "`" * ticks + "`"
    pad = " " if ticks else ""
    return f"{fence}{pad}{text}{pad}{fence}"


def _block(text: str, file: str) -> list[str]:
    # A fence must be longer than any backtick run inside the snippet.
    text = hide_secrets(text)
    ticks = max((len(m) for m in re.findall(r"`+", text)), default=0)
    fence = "`" * max(3, ticks + 1)
    suffix = "." + file.rsplit(".", 1)[-1] if "." in file else ""
    return [f"{fence}{FENCE_LANG.get(suffix, '')}", text, fence]


def _where(file: str, line: int | None) -> str:
    return _code(f"{file}:{line}" if line else file)


def _summary(r: ScanResult) -> list[str]:
    counts = r.counts()
    stack = ", ".join(r.stack) if r.stack else "not detected"
    return [
        f"vibexray {r.version} · {r.generated_at} · {scope(r)}",
        "",
        f"- {plural(len(r.findings), 'finding')} across {plural(len({f.file for f in r.findings}), 'file')} "
        f"out of {r.files_scanned:,} scanned. {counts['fake']} demo, {counts['security']} security, "
        f"{counts['ai']} AI.",
        f"- {plural(len(r.questions), 'question')} for the PM at scan time.",
        f"- Project tools · {hide_secrets(stack)}.",
        f"- {hide_secrets(app_line(r))}",
        *[f"- {row}" for row in coverage(r)],
        "",
    ]


def _start(r: ScanResult) -> list[str]:
    out = ["## Check first", ""]
    for f in priorities(r):
        out += [
            f"- **{f.severity.capitalize()}** {_where(f.file, f.line)}. {hide_secrets(f.pm_text)}",
            f"  {verify_step(f)}",
        ]
    if not r.findings:
        out += ["No findings to rank. Confirm the main workflow with a real record."]
    return out + [""]


def _inventory(r: ScanResult) -> list[str]:
    out = ["## Project setup", ""]
    if not r.inventory:
        return out + ["No supported package manifests found in the scanned files.", ""]
    out += ["These manifests describe the project. Check each script before running it.", ""]
    for item in r.inventory:
        out.append(f"- {_where(item['file'], item['line'])} · {manifest_detail(item)}")
    return out + [""]


def _parts(r: ScanResult) -> list[str]:
    out = [
        "## Parts map",
        "",
        f"The map covers {len(r.parts):,} of {plural(r.files_scanned, 'file')} from the scan. "
        "Each file appears once, under the strongest suggested action.",
        "",
    ]
    for lbl in LABELS:
        parts = [p for p in r.parts if p.label == lbl]
        out += [f"### {LABEL_NAMES[lbl]} ({len(parts)})", "", LABEL_MEANING[lbl], ""]
        if not parts:
            out += ["None.", ""]
            continue
        for p in parts:
            why = f": {', '.join(p.reasons)}" if p.reasons else ""
            out.append(f"- {_code(p.file)}{why}")
        out.append("")
    return out


def _finding(f: Finding) -> list[str]:
    out = [f"#### `{f.rule_id}` at {_where(f.file, f.line)}", ""]
    if f.end_line and f.end_line != f.line:
        out.append(f"- Lines {f.line} to {f.end_line}.")
    if f.related_file:
        out.append(f"- Related: {_where(f.related_file, f.related_line)}")
    out += [
        f"- {found_by(f)}.",
        f"- Severity: {f.severity}. Label: {LABEL_NAMES.get(f.label, f.label)}.",
        f"- The PM sees: {hide_secrets(f.pm_text)}",
        f"- Fix: {hide_secrets(f.engineer_text)}",
        "",
        *_block(f.snippet, f.file),
        "",
    ]
    if f.related_snippet and f.related_file:
        out += ["Related code:", "", *_block(f.related_snippet, f.related_file), ""]
    if f.quote and f.quote not in f.snippet:
        out += ["Checked quote", "", *_block(f.quote, f.file), ""]
    return out


def _findings(r: ScanResult) -> list[str]:
    out = ["## Findings", ""]
    for group in GROUPS:
        found = by_group(r, group)
        out += [f"### {GROUP_TITLES[group]} ({len(found)})", ""]
        if not found:
            out += [f"No {GROUP_TITLES[group].lower() if group != 'ai' else 'AI'} findings.", ""]
            continue
        for f in found:
            out += _finding(f)
    return out


def _rejected(r: ScanResult) -> list[str]:
    # The engineer sees every rule finding that the review removed, and why.
    if not r.rejected:
        return []
    n = len(r.rejected)
    out = [
        "## Rule findings the AI review removed",
        "",
        f"The AI review removed {plural(n, 'rule finding')} as false alarms. "
        "Check each reason before you trust it.",
        "",
    ]
    for rej in r.rejected:
        f = rej.finding
        out.append(f"- {_where(f.file, f.line)} `{f.rule_id}`: {hide_secrets(rej.reason)}")
    return out + [""]


def _app(r: ScanResult) -> list[str]:
    run = r.app_run
    out = ["## What the app does", ""]
    state = APP_STATES.get(run.state, "The app did not run.")
    out.append(f"{state} {hide_secrets(run.reason)}".strip())
    out.append("")
    if run.command:
        out.append(f"- Command: {_code(run.command)}")
    if run.url:
        out.append(f"- URL: {_code(run.url)}")
    if run.missing_env:
        out.append(
            f"- Settings in the source files · {', '.join(_code(v) for v in run.missing_env)}"
        )
    if run.command or run.url or run.missing_env:
        out.append("")
    if run.state == "ran" and not run.pages:
        out += ["No pages found.", ""]
    for p in run.pages:
        status = f" (status {p.status})" if p.status else ""
        title = f" {hide_secrets(p.title)}" if p.title else ""
        out += [f"### {_code(p.path)}{title}{status}", ""]
        for name, items in (
            ("Buttons", p.buttons),
            ("Inputs", p.inputs),
            ("Console errors", p.console_errors),
        ):
            out.append(f"- {name}: {'none' if not items else len(items)}")
            out += [f"  - {_code(i)}" for i in items]
        out.append("")
    return out


def _questions(r: ScanResult) -> list[str]:
    out = ["## Open questions for the PM", ""]
    if not r.questions:
        return [*out, "No open questions.", ""]
    for i, q in enumerate(r.questions, start=1):
        src = f"Source: {_where(q.file, q.line)}" if q.file else "Source: the PM's build chat"
        out += [f"{i}. {hide_secrets(q.text)}", f"   Why: {hide_secrets(q.why)} {src}."]
    return [*out, ""]


def _chat(r: ScanResult) -> list[str]:
    h = r.history
    out = ["## What the PM asked for in the build chat", ""]
    if h.source == "none" or not h.prompts:
        return [*out, f"No build chat found for this folder. {h.note}".strip(), ""]
    out += [f"From {chat_source(h.source)}, {plural(h.sessions, 'chat')}, oldest first.", ""]
    for p in h.prompts:
        text = hide_secrets(p.text).replace("\n", " ")
        out.append(f"- {p.when or 'No date'}: {text}")
    return [*out, ""]


AGENT_STEPS = [
    "Start with high priority findings. Read the cited lines before making changes.",
    "Replace demo behavior and preserve unrelated code in the same file.",
    "For Rewrite files, agree on the expected behavior and add a test.",
    "Verify Keep files in the main workflow. Ask the owner about files marked Check.",
    "Ask the PM the open questions before you build. Do not guess the answers.",
]


def handoff_sections(r: ScanResult) -> tuple[str, str]:
    """Share the exact Markdown around the editable PM decisions with the offline report."""
    before = [f"# Handoff: {hide_secrets(r.app_name)}", "", *_summary(r), *_start(r)]
    lines = _inventory(r) + _findings(r) + _rejected(r) + _app(r) + _parts(r) + _chat(r)
    lines += ["## Instructions for a coding agent", ""]
    lines += [f"{i}. {step}" for i, step in enumerate(AGENT_STEPS, start=1)]
    return "\n".join(before) + "\n", "\n".join(lines) + "\n"


def render_markdown(result: ScanResult) -> str:
    before, after = handoff_sections(result)
    return before + "\n".join(_questions(result)) + "\n" + after
