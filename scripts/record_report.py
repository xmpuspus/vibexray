"""Record a real browser walk through a vibexray report and save it as a GIF.

The main recording follows one callback from its source to the saved Markdown.
Feature recordings open one section each. Chromium sends the painted frames as PNGs
with timestamps. ffmpeg joins them and gifsicle optimizes the result.

    uv run python scripts/record_report.py tmp/hero/report/report.html docs/media/report.gif
"""

from __future__ import annotations

import argparse
import base64
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from playwright.sync_api import sync_playwright
from video_to_gif import to_gif

FEATURE = {"width": 960, "height": 610}
# Frame the filtered finding and the whole decision list at the same scale.
STORY = {"width": 1040, "height": 536}
SECTIONS = ("decisions", "first", "parts", "fake", "risks", "setup", "app", "chat", "engineer")
ANSWER = "Send the request to the support queue. Confirm the time only after an agent accepts."


def save_decision(page) -> str:
    field = page.get_by_role(
        "textbox", name="Who should confirm the callback booking? Your decision"
    )
    field.fill(ANSWER)
    page.wait_for_timeout(2100)
    with page.expect_download() as saved:
        page.locator("#download").click()
    content = saved.value.path().read_text()
    if ANSWER not in content or "Source src/tools.ts:188" not in content:
        raise RuntimeError("Missing callback decision or source in downloaded handoff")
    return content


def walk_callback(page) -> None:
    page.wait_for_timeout(2500)
    card = page.locator("#fake .card:visible")
    card.locator("summary").click()
    card.get_by_text("bookedSlots.add(key);", exact=True).wait_for()
    page.mouse.move(0, 0)
    page.wait_for_timeout(3100)
    page.locator("#decisions").evaluate("section => section.scrollIntoView()")
    page.wait_for_timeout(1800)
    content = save_decision(page)
    page.wait_for_timeout(1000)
    page.locator("#preview").click()
    page.mouse.move(0, 0)
    if page.locator("dialog pre").text_content() != content:
        raise RuntimeError("Preview differs from the downloaded handoff")
    page.wait_for_timeout(500)


def interact(page, sid: str) -> None:
    if sid == "decisions":
        page.wait_for_timeout(950)
        save_decision(page)
    if sid in ("fake", "risks") and page.locator(f"#{sid} select").count():
        page.locator(f"#{sid} select").select_option("high")
        page.wait_for_timeout(600)
        page.locator(f"#{sid} .card:visible summary").first.click()


def settle(page) -> None:
    """Wait until a smooth scroll stops, so each stop holds still for its full time."""
    last, same = None, 0
    for _ in range(60):
        y = page.evaluate("window.scrollY")
        same = same + 1 if y == last else 0
        if same >= 3:
            return
        last = y
        page.wait_for_timeout(100)


def walk_section(page, sid: str) -> None:
    """Scroll into one section, hold, then scroll through it until its end is on screen."""
    page.wait_for_timeout(800)
    page.evaluate("id => document.getElementById(id).scrollIntoView({behavior: 'smooth'})", sid)
    settle(page)
    interact(page, sid)
    if sid == "decisions":
        page.wait_for_timeout(1200)
        page.get_by_role("button", name="Does the return request need staff approval").click()
        page.mouse.move(0, 0)
        page.wait_for_timeout(2500)
        page.get_by_role("button", name="Who should confirm the callback booking").click()
        page.mouse.move(0, 0)
        if page.locator(".q textarea:visible").input_value() != ANSWER:
            raise RuntimeError("Switching questions lost the callback decision")
        page.wait_for_timeout(500)
        return
    page.wait_for_timeout(2500)
    for _ in range(4):
        rest = page.evaluate(
            "id => document.getElementById(id).getBoundingClientRect().bottom - innerHeight", sid
        )
        if rest <= 40:
            break
        page.evaluate("dy => window.scrollBy({top: dy, behavior: 'smooth'})", min(rest + 24, 480))
        settle(page)
        page.wait_for_timeout(2200)
    page.wait_for_timeout(800)


def record(report: Path, work: Path, section: str | None = None) -> Path:
    frames: list[tuple[float, bytes]] = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport=FEATURE if section else STORY)
        page.goto(report.resolve().as_uri())
        page.wait_for_load_state("networkidle")
        if section:
            if not page.locator(f"#{section}").count():
                raise SystemExit(f"{report} has no #{section} section")
            if section == "app" and not page.locator("#app img").count():
                raise SystemExit("The app recording requires a scan with page screenshots.")
            page.evaluate("id => document.getElementById(id).scrollIntoView()", section)
        else:
            search = page.locator("#fake input")
            search.fill("booked callback")
            search.blur()
            page.locator("#fake").evaluate("section => section.scrollIntoView()")
        settle(page)
        cdp = page.context.new_cdp_session(page)

        def on_frame(params: dict) -> None:
            frames.append((params["metadata"]["timestamp"], base64.b64decode(params["data"])))
            cdp.send("Page.screencastFrameAck", {"sessionId": params["sessionId"]})

        cdp.on("Page.screencastFrame", on_frame)
        cdp.send("Page.startScreencast", {"format": "png", "everyNthFrame": 1})
        if section:
            walk_section(page, section)
        else:
            walk_callback(page)
        end = time.time()
        cdp.send("Page.stopScreencast")
        browser.close()
    # The screencast sends a frame only when the page changes, so each frame lasts until the next.
    lines = []
    for i, (stamp, png) in enumerate(frames):
        path = work / f"f{i:05d}.png"
        path.write_bytes(png)
        nxt = frames[i + 1][0] if i + 1 < len(frames) else end
        lines += [f"file '{path}'", f"duration {max(nxt - stamp, 0.01):.3f}"]
    lines.append(f"file '{work / f'f{len(frames) - 1:05d}.png'}'")
    (work / "frames.txt").write_text("\n".join(lines) + "\n")
    video = work / "walk.mp4"
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0"]
        + ["-i", str(work / "frames.txt"), "-fps_mode", "vfr", "-c:v", "libx264"]
        + ["-crf", "0", "-preset", "veryfast", "-pix_fmt", "yuv444p", str(video)],
        check=True,
    )
    return video


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("report", type=Path, help="report.html from a vibexray scan")
    parser.add_argument("gif", type=Path, help="Output GIF path")
    parser.add_argument(
        "--section",
        choices=SECTIONS,
        help="Record one section only, for a feature GIF",
    )
    args = parser.parse_args(argv)
    if not args.report.is_file():
        parser.error(f"{args.report} is not a file")
    for tool in ("ffmpeg", "gifsicle"):
        if shutil.which(tool) is None:
            parser.error(f"{tool} is not installed")
    with tempfile.TemporaryDirectory() as tmp:
        video = record(args.report, Path(tmp), args.section)
        # The screencast sends no frame for a still screen, so the last frame needs its hold.
        to_gif(
            video,
            args.gif,
            width=(FEATURE if args.section else STORY)["width"],
            fps=10,
            lossy=0,
            hold=2.5 if args.section else 3.8,
        )
    print(f"Wrote {args.gif} ({args.gif.stat().st_size // 1024} KB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
