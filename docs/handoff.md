# Use the handoff across two scans

## Capture the first scan

Run these commands from the parent folder of the prototype.

```bash
vibexray scan ./my-prototype --out before --open
vibexray rules
```

Expand the scope row under the headline. It shows the source snapshot, exclusions and review counts. Check whether the app ran and whether the scanner read chat prompts. A skipped step leaves an explanation in the report.

The scanner reads supported text files up to 400,000 bytes. It skips dependency and build folders, lockfiles, symlinks and its own reports. It counts each skipped folder once. A source snapshot covers the relative paths and decoded text of files the scanner read. It does not cover dependencies, the live database or the state of an external service.

Open **Check first** for up to three priority findings. Click a file and line to open the supporting code. On a phone, tap **More** to see all sections. Search and priority filters affect the visible cards. The download keeps every finding.

Press Tab to reach the skip link. Press Enter to jump to the decisions or first checks. Use **Back to sections** to return to the navigation. If you expand **More** with the keyboard, the next Tab reaches the first new link.

## Read the counts

The headline counts findings. The line below counts distinct files across all groups. Each finding has one priority. A file can have many findings.

The demo has 22 findings in six of 11 scanned files. Four files have demo findings and four have risk findings. Two files appear in both groups.

The file map covers app code and other files with findings. This gives nine mapped files in the demo. Each file appears once, under the strongest suggested action. The bar track shows all nine. Choose a label to jump to its file list.

**Replace demo code** keeps the JSON label `throwaway`. Check the cited lines before you replace anything. Other code in the same file can still work.

## Add a review

Claude Code and Codex can write a review using the [skill checklist and entry format](../skills/vibexray/SKILL.md). To import one that you already have, run the following command.

```bash
vibexray review before --input before/review.json
```

Put review input inside the report folder or outside the source tree. The command compares the source snapshot and checks each cited quote. It replaces the earlier review, including any decisions to remove rule findings. Read `review-result.json` for the kept count and reasons for drops, duplicates and removals.

If the source changed, scan again and update the citations. If the scan predates 0.2.0, run a fresh scan first. You can still compare older JSON reports.

## Save the PM decisions

Enter the answers in `report.html`. Leave a field empty to keep that question open. Choose **Download handoff** before closing the tab. The file includes the decisions, original questions, citations, setup details, findings and checks. The report uses neither network requests nor browser storage to save answers.

The report marks the answer and stops the download if it recognizes a key or password pattern. Remove the value before trying again. Check your downloads folder for the file. If the browser blocks downloads or disables JavaScript, edit a copy of `handoff.md` instead.

## Check the changes

```bash
vibexray scan ./my-prototype --out after
vibexray compare before after --json --fail-on-new medium
```

Import a comparable review into each report before comparing reviewed scans. Compare matches each occurrence once. It uses the source, rule, category, path and quote or snippet after normalizing whitespace. A line number can change. If the evidence changes, the comparison can lose the match. Confirm the fix in the app.

The comparison JSON has `counts`, `warnings`, `new`, `changed_priority`, `no_longer_observed` and `recurring`. Matched pairs include `before` and `after` references. A reference has a relative file, line, rule ID, category, source and severity. The threshold checks new findings only.

## Read the scan JSON

| Field | Meaning |
|---|---|
| `source_digest` | SHA-256 of the length-prefixed paths and text in scan order |
| `skipped` | Counts for excluded or unreadable folders, symlinks, unsupported files, oversized files and read errors |
| `inventory` | One entry per supported nonempty manifest with `file`, `line`, `stack`, `scripts` and `tests`. The line marks the manifest. |
| `review_summary` | Null before import. An import records `total`, `kept`, `dropped`, `duplicates` and `rejected`, even for an empty review. |
| `app_run` | Run state, reason and optional page observations |
| `history` | Chat source, session count, prompts and explanatory note |
| `questions` | Questions at scan time. The downloaded Markdown carries the answers. |

## Fix common problems

| Symptom | Next step |
|---|---|
| App skipped | Use `--run` only for trusted code. The runner looks for a root entry. Check Project setup for nested packages. |
| Missing Chromium | Run `python3 -m playwright install chromium` in the environment with the run extra. |
| App fails to start | Check the package manager, scripts, missing settings and database needs. The temporary copy omits environment files. |
| Unexpectedly few results | Check the source folder, file counts, excluded entries and review status. Recheck the workflow by hand. |
| Unexpected comparison | Check the target, version, review status and scope warnings. Use matching scan options. |

## Record the demos

Install the development dependencies, Chromium, ffmpeg and gifsicle. The terminal demo also uses VHS. Run the targets from the repository root.

```bash
make gif
make feature-gifs
make cli-gif
make showcase
make corpus
make app-gif
```

The first four targets use the [recorded review and matching source](../tests/fixtures/review/). The browser recording enters an example PM decision and downloads the real handoff. The terminal compares two scans of that source, one with the review. The separate app recording starts the pinned Next.js support bot and needs page screenshots to succeed.

## Check an installed release

Build the wheel after the local checks. Install it in a fresh environment and run all four commands against the recorded support bot.

```bash
uv build
uv venv tmp/release-smoke
uv pip install --python tmp/release-smoke/bin/python dist/vibexray-0.2.0-py3-none-any.whl
python3 scripts/smoke_release.py tmp/release-smoke/bin/vibexray 0.2.0
```
