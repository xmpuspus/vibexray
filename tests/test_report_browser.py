"""Open report.html in Chromium at three screen sizes. Every scan runs the real rules."""

import json
import os
from pathlib import Path

import pytest
from test_report import REVIEW, SECTIONS, scan_fixture, with_history

from vibexray.cli import scan
from vibexray.report import write_reports
from vibexray.review import apply_review

pytestmark = pytest.mark.browser
sync_api = pytest.importorskip("playwright.sync_api")

VIEWPORTS = {"desktop": (1920, 1080), "laptop": (1440, 900), "phone": (390, 844)}
CORPUS = Path(os.environ.get("VIBEXRAY_CORPUS", Path(__file__).parents[1] / ".cache" / "corpus"))


@pytest.fixture(scope="module")
def browser():
    with sync_api.sync_playwright() as p:
        b = p.chromium.launch()
        yield b
        b.close()


def full_report(tmp_path, monkeypatch) -> Path:
    result = with_history(scan_fixture("SliceIQ", tmp_path), monkeypatch)
    return write_reports(result, tmp_path / "full")["html"]


def empty_report(tmp_path, _monkeypatch) -> Path:
    target = tmp_path / "empty-app"
    target.mkdir()
    result = scan(target, tmp_path / "empty", run=False, history_mode="none")
    return write_reports(result, tmp_path / "empty")["html"]


def big_report(tmp_path, _monkeypatch) -> Path:
    repo = CORPUS / "yana-contabila"
    if not repo.is_dir():
        pytest.skip("corpus not fetched; set VIBEXRAY_CORPUS")
    result = scan(repo, tmp_path / "big", run=False, history_mode="none")
    return write_reports(result, tmp_path / "big")["html"]


def review_report(tmp_path, _monkeypatch) -> Path:
    # The review text runs longer than rule text, so it tests wrapping hardest.
    out = tmp_path / "review"
    result = scan(REVIEW / "Snodrod__ai-support-agent", out, run=False, history_mode="none")
    write_reports(result, out)
    apply_review(out, REVIEW / "review.json")
    return out / "report.html"


def open_report(browser, html: Path, size: tuple[int, int]):
    page = browser.new_page(viewport={"width": size[0], "height": size[1]})
    seen = {"errors": [], "requests": []}
    page.on("console", lambda m: m.type == "error" and seen["errors"].append(m.text))
    page.on("pageerror", lambda e: seen["errors"].append(str(e)))
    page.on("request", lambda r: seen["requests"].append(r.url))
    page.goto(html.as_uri())
    page.wait_for_load_state("load")
    return page, seen


def overflow(page) -> int:
    return page.evaluate("document.documentElement.scrollWidth - window.innerWidth")


@pytest.mark.parametrize("build", [full_report, empty_report, big_report, review_report])
@pytest.mark.parametrize("viewport", list(VIEWPORTS))
def test_report_fits_and_shows_every_section(browser, tmp_path, monkeypatch, build, viewport):
    html = build(tmp_path, monkeypatch)
    page, seen = open_report(browser, html, VIEWPORTS[viewport])
    try:
        assert overflow(page) <= 0, "page scrolls sideways"
        for sid in SECTIONS:
            section = page.locator(f"section#{sid}")
            assert section.is_visible(), sid
            heading = section.locator("h2").inner_text().strip()
            assert heading, sid
            body = section.inner_text().replace(heading, "", 1)
            assert len(body.split()) > 5, f"{sid} looks blank"
        # Opened code boxes must scroll inside themselves, never widen the page.
        page.evaluate("document.querySelectorAll('details').forEach(d => d.open = true)")
        assert overflow(page) <= 0, "an opened code box widens the page"
        assert seen["errors"] == []
        stray = [u for u in seen["requests"] if not u.startswith(("file://", "data:"))]
        assert stray == []
        assert seen["requests"] == [html.as_uri()]
    finally:
        page.close()


def test_first_screen_shows_the_answer(browser, tmp_path, monkeypatch):
    html = full_report(tmp_path, monkeypatch)
    for name in ("laptop", "phone"):
        width, height = VIEWPORTS[name]
        page, _ = open_report(browser, html, (width, height))
        try:
            for selector in ("h1", ".stats", "#decisions h2", "#decisions .pick"):
                box = page.locator(selector).first.bounding_box()
                assert box and box["y"] < height, (name, selector)
        finally:
            page.close()


def test_phone_toggles_are_big_enough_to_tap(browser, tmp_path, monkeypatch):
    html = full_report(tmp_path, monkeypatch)
    page, _ = open_report(browser, html, VIEWPORTS["phone"])
    try:
        heights = page.evaluate(
            "[...document.querySelectorAll('summary')].map(s => s.getBoundingClientRect().height)"
        )
        assert heights and min(heights) >= 44
    finally:
        page.close()


def test_print_opens_every_code_box(browser, tmp_path, monkeypatch):
    html = full_report(tmp_path, monkeypatch)
    page, seen = open_report(browser, html, VIEWPORTS["laptop"])
    try:
        page.emulate_media(media="print")
        page.evaluate("window.dispatchEvent(new Event('beforeprint'))")
        closed = page.evaluate(
            "[...document.querySelectorAll('details')].filter(d => !d.open).length"
        )
        assert closed == 0
        assert seen["errors"] == []
    finally:
        page.close()


def test_answer_download_preserves_evidence_and_open_items(browser, tmp_path, monkeypatch):
    html = review_report(tmp_path, monkeypatch)
    page, seen = open_report(browser, html, VIEWPORTS["phone"])
    try:
        fields = page.locator(".q textarea")
        original = html.with_name("handoff.md").read_text()
        assert fields.count() > 1
        assert fields.first.get_attribute("aria-describedby") == "why-1"
        fields.first.fill("sk-" + "A1b2C3d4" * 4)
        assert page.locator("#download").is_disabled()
        assert page.locator("#preview").is_disabled()
        assert "private" in page.locator("#progress").inner_text()
        assert fields.first.get_attribute("aria-invalid") == "true"
        assert "error-1" in fields.first.get_attribute("aria-describedby").split()
        assert page.locator("#error-1").is_visible()
        answer = "Require staff approval for returns.\n\n## Follow up with support."
        fields.first.fill(answer)
        assert not page.locator("#error-1").is_visible()
        assert fields.first.get_attribute("aria-describedby") == "why-1"
        assert page.locator("#progress").inner_text() == f"1 of {fields.count()} answered"
        with page.expect_download() as downloaded:
            page.locator("#download").click()
        assert downloaded.value.suggested_filename == "handoff-with-decisions.md"
        assert "Download requested" in page.locator("#progress").inner_text()
        saved = tmp_path / downloaded.value.suggested_filename
        downloaded.value.save_as(saved)
        content = saved.read_text()
        assert "### 1. Answered" in content and "### 2. Open" in content
        assert "    ## Follow up with support." in content
        assert "## Open questions for the PM" not in content
        assert content.split("## Project setup")[1] == original.split("## Project setup")[1]
        assert "Lines 80 to 87." in content
        assert "await sleep(tracking_number.endsWith" in content
        assert html.with_name("handoff.md").read_text() == original
        assert page.locator(".qt").first.inner_text() in content
        assert "Source src/tools.ts:188" in content
        page.locator("#preview").click()
        assert page.locator("dialog pre").text_content() == content
        page.keyboard.press("Escape")
        assert not page.locator("dialog").is_visible()
        assert overflow(page) <= 0
        assert seen == {"errors": [], "requests": [html.as_uri()]}
    finally:
        page.close()


@pytest.mark.parametrize("width", [320, 960])
def test_each_decision_keeps_its_answer_and_citation(browser, tmp_path, monkeypatch, width):
    page, seen = open_report(browser, review_report(tmp_path, monkeypatch), (width, 700))
    try:
        callback = page.locator(".q").filter(has_text="confirm the callback")
        returns = page.locator(".q").filter(has_text="return request")
        answer = "Wait for a support agent to confirm the time."
        callback.locator("textarea").fill(answer)
        returns.locator(".pick").click()
        assert page.locator(".q textarea:visible").count() == 1
        assert returns.locator("textarea").is_visible()
        assert returns.locator("textarea").input_value() == ""
        link = returns.locator(".qf a")
        assert "src/tools.ts:159" in link.inner_text()
        link.click()
        target = page.locator(link.get_attribute("href"))
        target.locator("pre").first.wait_for()
        assert "approves a refund" in target.locator("xpath=ancestor::article").inner_text()
        assert "requestConfirmation" in target.locator("pre").first.inner_text()
        page.locator("#decisions").evaluate("e => e.scrollIntoView()")
        before = page.evaluate("window.scrollY")
        callback.locator(".pick").click()
        if width == 960:
            assert page.evaluate("window.scrollY") == before
        assert callback.locator("textarea").input_value() == answer
        page.emulate_media(media="print")
        assert page.locator(".print-answer:visible").count() == page.locator(".q").count()
        assert callback.locator(".print-answer").inner_text() == answer
        assert returns.locator(".print-answer").inner_text() == "Open"
        assert seen["errors"] == []
    finally:
        page.close()


def test_filters_and_question_evidence(browser, tmp_path, monkeypatch):
    html = review_report(tmp_path, monkeypatch)
    page, seen = open_report(browser, html, VIEWPORTS["laptop"])
    try:
        assert page.locator("#fake output").inner_text() == "10 of 10 findings"
        page.locator("#fake input").fill("booked callback")
        assert page.locator("#fake output").inner_text() == "1 of 10 findings"
        page.locator("#risks input").fill("no matching report card")
        assert page.locator("#risks .card:visible").count() == 0
        assert "No matches" in page.locator("#risks output").inner_text()
        link = page.locator(".qf a").first
        target = page.locator(link.get_attribute("href"))
        link.click()
        target.locator("pre").first.wait_for()
        assert target.evaluate("d => d.open")
        target.locator("summary").click()
        assert not target.evaluate("d => d.open")
        link.click()
        assert target.evaluate("d => d.open")
        page.locator("#risks select").select_option("high")
        assert page.locator("#risks .high.card:visible").count() > 0
        assert page.locator("#risks .medium.card:visible").count() == 0
        page.locator("#risks button").click()
        assert page.locator("#risks .medium.card:visible").count() > 0
        assert seen["errors"] == []
    finally:
        page.close()


@pytest.mark.parametrize("width", [320, 375, 1920])
def test_keyboard_path_and_tap_targets(browser, tmp_path, monkeypatch, width):
    html = review_report(tmp_path, monkeypatch)
    page, seen = open_report(browser, html, (width, 812))
    try:
        page.keyboard.press("Tab")
        assert page.locator(".skip:focus").count() == 1
        page.keyboard.press("Enter")
        page.locator("#decisions:focus").wait_for()
        page.keyboard.press("Tab")
        assert page.locator("#download:focus").count() == 1
        page.locator("#decisions .back").click()
        page.locator("#sections:focus").wait_for()
        if width < 760:
            page.locator(".more-links button").focus()
            page.keyboard.press("Enter")
            page.keyboard.press("Tab")
            assert page.locator("nav a:focus").get_attribute("href") == "#fake"
            page.keyboard.press("Enter")
            page.locator("#fake:focus").wait_for()
        page.evaluate("document.querySelectorAll('details').forEach(d => d.open = true)")
        small = page.evaluate("""[...document.querySelectorAll('a,button,select,input,textarea,summary')]
            .filter(e => e.offsetHeight && (e.offsetHeight < 44 || e.offsetWidth < 44))
            .map(e => [e.tagName, e.textContent, e.offsetWidth, e.offsetHeight])""")
        assert not small, small
        assert overflow(page) <= 0
        assert seen == {"errors": [], "requests": [html.as_uri()]}
    finally:
        page.close()


def test_chart_matches_file_counts_and_priority_totals(browser, tmp_path, monkeypatch):
    html = review_report(tmp_path, monkeypatch)
    data = json.loads(html.with_name("vibexray.json").read_text())
    page, _ = open_report(browser, html, (375, 812))
    try:
        files = {f["file"] for f in data["findings"]}
        text = page.locator(".lede").inner_text()
        assert f"flagged {len(files)} of {data['files_scanned']} files" in text
        for priority in ("high", "medium", "low"):
            assert int(page.locator(f".stats .{priority} b").inner_text()) == sum(
                f["severity"] == priority for f in data["findings"]
            )
        total = len(data["parts"])
        for label, count in data["label_counts"].items():
            link = page.locator(f'.distribution a[href="#files-{label}"]')
            row = link.locator("xpath=ancestor::tr")
            assert int(row.locator(".value").inner_text()) == count
            width = row.locator(".scale").bounding_box()["width"]
            mark = row.locator(".scale span").bounding_box()["width"]
            assert mark == pytest.approx(width * count / total, abs=0.5)
            link.click()
            page.locator(f"#files-{label}:focus").wait_for()
    finally:
        page.close()
