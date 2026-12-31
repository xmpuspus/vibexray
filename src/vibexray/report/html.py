"""The PM's report: one self-contained HTML file with no network requests."""

from __future__ import annotations

import base64
import hashlib
import json
import mimetypes
import re
from html import escape
from pathlib import Path

from vibexray.model import LABELS, Finding, Page, ScanResult
from vibexray.report.assets import CSS, JS
from vibexray.report.common import (
    LABEL_MEANING,
    LABEL_NAMES,
    by_group,
    cards,
    chat_source,
    coverage,
    found_by,
    headline,
    hide_secrets,
    manifest_detail,
    parts_with,
    plural,
    priorities,
    scope,
    verify_step,
)
from vibexray.report.markdown import handoff_sections
from vibexray.rules import base

EMPTY_FINDINGS = "No fake parts found"
EMPTY_RUN = "The app did not run"
EMPTY_HISTORY = "No build chat found for this folder"

# Long lists show this many rows. The rest sit behind a "Show more" toggle.
SHOWN = 8
SHOWN_PROMPTS = 12
PRIORITY = {"high": "High priority", "medium": "Medium priority", "low": "Low priority"}
RISK = {"high": "High risk", "medium": "Medium risk", "low": "Low risk"}
# A no-break space keeps "4 can break." together, so "4" never ends a line alone.
NB_BREAK = "\u00a0can\u00a0break."


def e(text: object) -> str:
    return escape(hide_secrets(str(text)))


# A flag such as --no-history must not split at its hyphen on a phone.
FLAG = re.compile(r"--[A-Za-z][\w-]*")


def _flags(text: str) -> str:
    return FLAG.sub(lambda m: f'<span class="nw">{m.group(0)}</span>', e(text))


def _path(text: str) -> str:
    # A break hint after each slash lets a long path wrap at a folder, not inside a name.
    return e(text).replace("/", "/<wbr>")


def _where(file: str, line: int | None) -> str:
    return _path(f"{file}:{line}" if line else file)


def _more(items: list[str], shown: int, tag: str = "ul", cls: str = "files") -> str:
    head = "".join(items[:shown])
    out = f'<{tag} class="{cls}">{head}</{tag}>' if head else ""
    rest = items[shown:]
    if rest:
        label = f"Show {len(rest):,} more" if head else f"Show all {len(rest):,}"
        out += (
            f'<details class="more"><summary>{label}</summary>'
            f'<{tag} class="{cls}">{"".join(rest)}</{tag}></details>'
        )
    return out


def _section(sid: str, title: str, body: str, sub: str = "") -> str:
    sub_html = f'<p class="sub">{sub}</p>' if sub else ""
    return f'<section id="{sid}" class="sec"><h2>{title}</h2>{sub_html}{body}</section>'


def _h1(r: ScanResult) -> str:
    h1 = e(headline(r)).replace(" can break.", NB_BREAK)
    # A short name like "yana-contabila" must not split at its hyphen. A long name may wrap.
    if len(r.app_name) <= 20:
        h1 = h1.replace(e(r.app_name), f'<span class="nw">{e(r.app_name)}</span>', 1)
    return h1


def _hero(r: ScanResult) -> str:
    fake, risky = parts_with(r, True), parts_with(r, False)
    counts = r.counts()
    n_q = len(r.questions)
    if r.files_scanned == 0:
        lede = "The folder has no source files that vibexray can read."
        step = "Run vibexray again on the folder that holds the app code."
    else:
        lede = (
            f"vibexray read {plural(r.files_scanned, 'file')} of {e(r.app_name)} on "
            f"{e(r.generated_at)} and flagged {plural(len(r.findings), 'place')} to review."
        )
        if r.stack:
            lede += f" The app uses {e(', '.join(r.stack))}."
        step = "Check the main workflow with your engineer before relying on unflagged code."
        if n_q:
            step = 'Answer the <a href="#decisions">questions below</a> and download the handoff.'

    def stat(n: int, label: str, detail: str, risk: bool) -> str:
        cls = "zero" if n == 0 else "risk" if risk else ""
        detail = detail if n else "None found"
        return (
            f'<div class="stat"><div class="n {cls}">{n:,}</div>'
            f'<div class="l">{label}</div><div class="d">{detail}</div></div>'
        )

    stats = (
        stat(
            fake,
            "fake part" if fake == 1 else "fake parts",
            f"{plural(counts['fake'], 'place')} with sample data, fake actions, or fixed values",
            True,
        )
        + stat(
            risky,
            "part can break" if risky == 1 else "parts can break",
            f"{plural(counts['security'], 'security risk')} and {plural(counts['ai'], 'AI risk')}",
            True,
        )
        + stat(
            n_q,
            "decision for you" if n_q == 1 else "decisions for you",
            "Answer them before the build starts",
            False,
        )
    )
    toc = "".join(
        f'<li><a href="#{sid}">{name}</a></li>'
        for sid, name in (
            ("decisions", "Decisions"),
            ("first", "Check first"),
            ("parts", "Real and fake"),
            ("fake", "What is fake"),
            ("risks", "What can break"),
            ("app", "What the app does"),
            ("setup", "Project setup"),
            ("chat", "Build chat"),
            ("engineer", "For your engineer"),
        )
    )
    limits = "".join(f"<li>{e(row)}</li>" for row in coverage(r))
    return (
        f'<div class="hero"><h1>{_h1(r)}</h1><p class="lede">{lede}</p>'
        f'<details class="scope"><summary>{e(scope(r))}</summary><ul>{limits}</ul></details>'
        f'<div class="stats">{stats}</div>'
        f'<p class="next">{step}</p><nav aria-label="Report sections"><ul class="toc">{toc}</ul></nav></div>'
    )


def _download_data(r: ScanResult) -> str:
    # Keep source text out of executable JS. Use the same checks for pasted answers as the scanner.
    patterns = [
        base.SECRET_VALUE,
        base.URL_PASSWORD,
        base.ENV_ASSIGN,
        base.NAMED_LITERAL,
        base.SIGNING_LITERAL,
        base.FALLBACK_LITERAL,
    ]
    payload = {
        "sections": handoff_sections(r),
        "sensitive": [p.pattern for p in patterns] + [r"-----BEGIN [A-Z ]*PRIVATE KEY-----"],
    }
    encoded = base64.b64encode(json.dumps(payload).encode()).decode()
    return f'<script type="application/octet-stream" id="handoff-data">{encoded}</script>'


def _anchor(f: Finding) -> str:
    key = json.dumps([f.file, f.line, f.rule_id, f.category])
    return "source-" + hashlib.sha256(key.encode()).hexdigest()[:16]


def _first(r: ScanResult) -> str:
    rows = "".join(
        f'<li><a href="#{_anchor(f)}"><code>{_where(f.file, f.line)}</code></a>'
        f"<strong>{e(f.pm_text)}</strong><span>{e(verify_step(f))}</span></li>"
        for f in priorities(r)
    )
    body = (
        f'<ol class="priorities">{rows}</ol>'
        if rows
        else (
            '<p class="empty">No findings to rank. Walk through the main task and confirm the result.</p>'
        )
    )
    return _section(
        "first",
        "Check first",
        body,
        "Start with the highest priority findings. Select a location to see its evidence."
        if rows
        else "",
    )


def _setup(r: ScanResult) -> str:
    rows = [
        f"<li><code>{_where(item['file'], item['line'])}</code>"
        f'<span class="why">{e(manifest_detail(item))}</span></li>'
        for item in r.inventory
    ]
    body = (
        _more(rows, SHOWN)
        or '<p class="empty">No supported package manifests found in the scanned files.</p>'
    )
    return _section(
        "setup",
        "Project setup",
        body,
        "These files list dependencies and scripts. A test tool in a manifest does not mean tests passed.",
    )


def _decisions(r: ScanResult) -> str:
    if not r.questions:
        return _section(
            "decisions",
            "You have no open decisions",
            '<p class="empty">No open questions found. '
            "vibexray found nothing that needs your answer before the build.</p>",
        )
    items = []
    for i, q in enumerate(r.questions, start=1):
        src = f"From <code>{_where(q.file, q.line)}</code>" if q.file else "From your build chat"
        finding = next((f for f in r.findings if (f.file, f.line) == (q.file, q.line)), None)
        if finding:
            src = f'<a href="#{_anchor(finding)}">{src}</a>'
        items.append(
            f'<li class="q"><span class="qn">{i}</span><div><label class="qt" for="answer-{i}">{e(q.text)}</label>'
            f'<p class="qw" id="why-{i}">{e(q.why)} <span class="qf">{src}.</span></p>'
            f'<textarea id="answer-{i}" aria-describedby="why-{i}" rows="2" maxlength="4000" '
            'placeholder="Your decision or leave open" autocomplete="off"></textarea>'
            '<p class="print-answer"></p></div></li>'
        )
    n = len(r.questions)
    title = f"You have {plural(n, 'decision')} to make"
    controls = (
        '<div class="answer-tools"><button type="button" id="download">Download handoff</button>'
        f'<span id="progress" role="status">0 of {n} answered</span></div>'
        '<p class="hint">Answers stay in this tab until you download. Leave out private information.</p>'
        "<noscript>Enable JavaScript to download answers or edit handoff.md directly.</noscript>"
    )
    return _section("decisions", title, controls + f'<ol class="qs">{"".join(items)}</ol>')


def _parts(r: ScanResult) -> str:
    if not r.parts:
        return _section(
            "parts",
            "No app code found",
            '<p class="empty">vibexray found no source files to sort into keep, rewrite, '
            "throw away, or check. Check that you scanned the right folder.</p>",
        )
    labels = r.label_counts()
    total = len(r.parts)
    other = total - labels["keep"]
    if other:
        title = f"Review {other:,} of {plural(total, 'part')} for possible changes"
    else:
        title = f"No changes flagged across {plural(total, 'part')}"
    sub = (
        "A part is one file of app code. Each part gets one label. The worst finding in it decides."
    )
    bar = "".join(
        f'<span class="b-{lbl}" style="flex:{labels[lbl]} 0 0"></span>'
        for lbl in LABELS
        if labels[lbl]
    )
    aria = ", ".join(f"{LABEL_NAMES[lbl]} {labels[lbl]}" for lbl in LABELS)
    legend = "".join(
        f'<li><i class="b-{lbl}"></i>{LABEL_NAMES[lbl]} {labels[lbl]:,}</li>' for lbl in LABELS
    )
    blocks = []
    for lbl in LABELS:
        parts = [p for p in r.parts if p.label == lbl]
        rows = []
        for p in parts:
            why = f'<span class="why">{e(", ".join(p.reasons))}</span>' if p.reasons else ""
            rows.append(f"<li><code>{_path(p.file)}</code>{why}</li>")
        if not rows:
            name = "throw away" if lbl == "throwaway" else lbl
            body = f'<p class="none">No parts to {name}.</p>'
        else:
            body = _more(rows, 0 if lbl == "keep" else SHOWN)
        blocks.append(
            f'<div class="lab {lbl}"><h3>{LABEL_NAMES[lbl]} <span class="c">{len(parts):,}</span>'
            f'</h3><p class="m">{LABEL_MEANING[lbl]}</p>{body}</div>'
        )
    body = (
        f'<div class="bar" role="img" aria-label="{aria}">{bar}</div>'
        f'<ul class="legend">{legend}</ul><div class="labels">{"".join(blocks)}</div>'
    )
    return _section("parts", title, body, sub)


def _location(f: Finding, show_fix: bool) -> str:
    rel = ""
    if f.related_file:
        rel = f'<p class="rel">Related: <code>{_where(f.related_file, f.related_line)}</code></p>'
        if f.related_snippet:
            rel += f"<pre><code>{e(f.related_snippet)}</code></pre>"
    own = f'<p class="own"><b>Fix:</b> {e(f.engineer_text)}</p>' if show_fix else ""
    return (
        f'<li><details id="{_anchor(f)}"><summary><code>{_where(f.file, f.line)}</code>'
        f'<span class="show"><span class="op">Show code</span><span class="cl">Hide code</span>'
        "</span></summary>"
        + (
            f'<p class="rel">Lines {f.line} to {f.end_line}</p>'
            if f.end_line and f.end_line != f.line
            else ""
        )
        + f"<pre><code>{e(f.quote or f.snippet)}</code></pre>{rel}{own}</details></li>"
    )


def _card(fs: list[Finding], words: dict[str, str], heading: str) -> str:
    first = fs[0]
    same_fix = len({f.engineer_text for f in fs}) == 1
    files = len({f.file for f in fs})
    sev = first.severity if first.severity in words else "low"
    lead = words[sev]
    if len(fs) > 1:
        lead += f", {plural(len(fs), 'place')}"
        if files > 1:
            lead += f" in {files:,} files"
    src_cls = "unchecked" if found_by(first).endswith("not checked") else ""
    fix = f" {e(first.engineer_text)}" if same_fix else ""
    locs = [_location(f, not same_fix) for f in fs]
    return (
        f'<article class="card {sev}"><{heading} class="ct">{e(first.pm_text)}</{heading}>'
        f'<p class="fix"><b class="pri {sev}">{lead}.</b>{fix} '
        f'<span class="src {src_cls}">{found_by(first)}.</span></p>'
        f"{_more(locs, SHOWN, cls='locs')}</article>"
    )


def _checked(r: ScanResult, claim: str) -> str:
    # An empty folder had nothing to check, so a sentence about checks would be false.
    return claim if r.files_scanned else "vibexray found no source files to check in this folder."


def _fake(r: ScanResult) -> str:
    found = by_group(r, "fake")
    if not found:
        return _section(
            "fake",
            EMPTY_FINDINGS,
            f'<p class="empty">{_checked(r, "It found no sample data, fake buttons, or fixed values posing as real ones.")}</p>',
        )
    files = len({f.file for f in found})
    verb = "is" if len(found) == 1 else "are"
    title = f"{plural(len(found), 'place')} in {plural(files, 'part')} {verb} fake"
    sub = "Each place shows sample data, fakes an action, or fixes a value in the code."
    return _section("fake", title, "".join(_card(c, PRIORITY, "h3") for c in cards(found)), sub)


def _risks(r: ScanResult) -> str:
    sec, ai = by_group(r, "security"), by_group(r, "ai")
    blocks = []
    for name, found, empty in (
        (
            "Security",
            sec,
            "No security risks found. "
            + _checked(r, "vibexray checked logins, database rules, and keys."),
        ),
        (
            "The AI",
            ai,
            "No AI risks found. "
            + _checked(r, "vibexray checked how the app calls the AI and what its tools do."),
        ),
    ):
        if found:
            body = "".join(_card(c, RISK, "h4") for c in cards(found))
            blocks.append(f"<h3>{name}: {plural(len(found), 'place')}</h3>{body}")
        else:
            blocks.append(f'<h3>{name}</h3><p class="empty">{empty}</p>')
    found = sec + ai
    if found:
        files = len({f.file for f in found})
        title = f"{plural(len(found), 'place')} in {plural(files, 'part')} can break"
        sub = (
            "A security risk lets the wrong person in. An AI risk lets the bot do the wrong thing."
        )
    else:
        title = "No risks flagged in this scan"
        sub = _checked(r, "vibexray found no security or AI risk in the code it read.")
    return _section("risks", title, "".join(blocks), sub)


def _image(path: str | None, base: Path | None) -> str:
    # Screenshots go into the file as data, so the report stays one file with no requests.
    if not path:
        return '<p class="none">No screenshot for this page.</p>'
    file = Path(path)
    # The app run stores paths relative to the report folder.
    if not file.is_absolute() and base is not None:
        file = base / file
    if not file.is_file():
        return '<p class="none">The screenshot file is missing.</p>'
    mime = mimetypes.guess_type(file.name)[0] or "image/png"
    data = base64.b64encode(file.read_bytes()).decode("ascii")
    return f'<img alt="Screenshot of this page" src="data:{mime};base64,{data}">'


def _chips(items: list[str], none: str, cls: str = "chips") -> str:
    if not items:
        return f'<p class="none">{none}</p>'
    return f'<ul class="{cls}">{"".join(f"<li>{e(i)}</li>" for i in items)}</ul>'


def _page(group: list[Page], base: Path | None) -> str:
    p = group[0]
    status = f" returned {p.status}" if p.status else ""
    title = e(p.title) if p.title else f"<code>{_path(p.path)}</code>"
    where = f'<p class="none"><code>{_path(p.path)}</code>{status}</p>'
    if len(group) > 1:
        paths = ", ".join(f"<code>{_path(q.path)}</code>" for q in group)
        where = f'<p class="none">These {len(group)} pages showed the same screen: {paths}</p>'
    return (
        f'<div class="page">{_image(p.screenshot, base)}<h3>{title}</h3>{where}'
        f'<p class="k">Buttons</p>{_chips(p.buttons, "No buttons found.")}'
        f'<p class="k">Inputs</p>{_chips(p.inputs, "No inputs found.")}'
        f'<p class="k">Errors in the browser</p>'
        f"{_chips(p.console_errors, 'No errors.', 'errs')}</div>"
    )


def _same_screens(pages: list[Page], base: Path | None) -> list[list[Page]]:
    """Group pages whose screenshots are the same bytes, such as many pages that show a login."""
    groups: dict[tuple, list[Page]] = {}
    for p in pages:
        file = Path(p.screenshot) if p.screenshot else None
        if file is not None and not file.is_absolute() and base is not None:
            file = base / file
        key = p.path
        if file is not None and file.is_file():
            key = hashlib.sha1(file.read_bytes()).hexdigest() + (p.title or "")
        groups.setdefault(
            (key, p.status, tuple(p.buttons), tuple(p.inputs), tuple(p.console_errors)), []
        ).append(p)
    return list(groups.values())


def _app(r: ScanResult, base: Path | None) -> str:
    run = r.app_run
    if run.state == "ran":
        how = f" with <code>{e(run.command)}</code>" if run.command else ""
        at = f" at <code>{e(run.url)}</code>" if run.url else ""
        sub = f"vibexray started the app{how}{at}. It opened up to eight pages without clicking buttons or submitting forms."
        if not run.pages:
            body = '<p class="empty">The app ran, but vibexray found no pages to open.</p>'
            return _section("app", "The app ran with no pages to open", body, sub)
        pages = "".join(_page(g, base) for g in _same_screens(run.pages, base))
        title = f"The app ran. vibexray opened {plural(len(run.pages), 'page')}."
        return _section("app", title, f'<div class="pages">{pages}</div>', sub)
    booted = run.state == "could_not_boot"
    title = "The app did not start" if booted else "vibexray did not start the app"
    reason = f" {_flags(run.reason)}" if run.reason else ""
    body = (
        f'<p class="empty">{EMPTY_RUN}{"." if booted else " in this scan."}{reason} '
        "The rest of this report comes from reading the code.</p>"
    )
    if run.missing_env:
        body += f'<p class="k">It needs these settings first</p>{_chips(run.missing_env, "")}'
    if run.command:
        body += f'<p class="sub">vibexray tried <code>{e(run.command)}</code>.</p>'
    return _section("app", title, body)


def _chat(r: ScanResult) -> str:
    h = r.history
    if h.source == "none" or not h.prompts:
        note = f" {_flags(h.note)}" if h.note else ""
        skipped = h.note.startswith("Skipped")
        title = "vibexray skipped your build chat" if skipped else EMPTY_HISTORY
        body = (
            f'<p class="empty">{EMPTY_HISTORY}{" in this scan" if skipped else ""}.{note} '
            "vibexray looks for Claude Code and Codex chats that ran in this folder.</p>"
        )
        return _section("chat", title, body)
    # The same prompt can reach both Claude Code and Codex. Show it once, with a count.
    seen: dict[tuple[str, str], int] = {}
    for p in h.prompts:
        seen[(p.when, p.text)] = seen.get((p.when, p.text), 0) + 1
    rows = []
    for (when, text), times in seen.items():
        rep = f'<p class="rep">You sent this {times} times.</p>' if times > 1 else ""
        rows.append(f"<li><time>{e(when or 'No date')}</time><div><p>{e(text)}</p>{rep}</div></li>")
    title = f"You sent {plural(len(h.prompts), 'prompt')} in {plural(h.sessions, 'build chat')}"
    sub = f"Your own prompts in {e(chat_source(h.source))}, oldest first."
    return _section("chat", title, _more(rows, SHOWN_PROMPTS, "ol", "chat"), sub)


def _engineer(r: ScanResult) -> str:
    if r.files_scanned == 0:
        body = (
            '<p class="callout">Run vibexray again on the folder that holds the app code. '
            "Then send <code>handoff.md</code> to your engineer. Today it lists no work.</p>"
        )
        return _section("engineer", "The handoff has no work for your engineer yet", body)
    labels = r.label_counts()
    todo = "".join(
        f"<li><b>{labels[lbl]:,}</b> {'part' if labels[lbl] == 1 else 'parts'} {text}</li>"
        for lbl, text in (
            ("rewrite", "to rewrite first"),
            ("throwaway", "to remove before launch"),
            ("check", "for a person to check"),
            ("keep", "without suggested changes"),
        )
    )
    body = (
        '<p class="callout">The original <code>handoff.md</code> lists the findings and open questions. '
        + (
            'Use <a href="#decisions">Download handoff</a> above to include your answers. '
            if r.questions
            else ""
        )
        + "Review the file before sharing it.</p>"
        f'<h3>What the handoff asks for</h3><ul class="todo">{todo}</ul>'
        '<p class="sub after">The file <code>vibexray.json</code> holds the same data for other tools. '
        "A scan reads code, so it cannot prove that the app is safe.</p>"
    )
    return _section("engineer", "Your engineer starts from handoff.md", body)


def render_html(result: ScanResult, base: Path | None = None) -> str:
    r = result
    sections = (
        _decisions(r)
        + _first(r)
        + _parts(r)
        + _fake(r)
        + _risks(r)
        + _app(r, base)
        + _setup(r)
        + _chat(r)
        + _engineer(r)
    )
    return (
        '<!doctype html><html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        '<link rel="icon" href="data:,">'
        f"<title>vibexray: {e(r.app_name)}</title><style>{CSS}</style></head><body>"
        f'<main class="wrap">{_hero(r)}{sections}</main>'
        f"{_download_data(r) if r.questions else ''}<script>{JS}</script></body></html>\n"
    )
