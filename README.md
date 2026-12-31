<p align="center"><img src="https://raw.githubusercontent.com/xmpuspus/vibexray/main/docs/media/logo.svg" alt="vibexray" width="84"></p>

<h1 align="center">vibexray</h1>

<p align="center"><strong>Turn an AI-built prototype into an engineering handoff.</strong></p>

The support bot in this demo promises a callback. It saves the time in memory and never sends the request to support.

vibexray shows the code behind the promise. The product manager can decide who confirms the booking and send the engineer a handoff with the source lines.

The command line runs 74 rules with Python 3.11 or newer. Claude Code and Codex can add a review. The scanner checks each review quote against the cited source lines.

```bash
pipx install vibexray
vibexray scan ./my-prototype --open
```

The default scan reads local files. Since 0.2.0, you opt in with `--run` to start a trusted app or `--history` to include local build prompts.

<p align="center"><img src="https://raw.githubusercontent.com/xmpuspus/vibexray/main/docs/media/report.gif" alt="The PM checks the callback code, records who confirms the booking and previews the downloaded handoff." width="1040"></p>

[Install](#install) · [Read the report](#read-the-report) · [Compare scans](#compare-scans) · [Measured results](#measured-results) · [Tool comparison](https://github.com/xmpuspus/vibexray/blob/main/docs/comparison.md) · [Changelog](https://github.com/xmpuspus/vibexray/blob/main/CHANGELOG.md)

## Install

### Claude Code

```bash
claude plugin marketplace add xmpuspus/vibexray
claude plugin install vibexray@vibexray
```

Open your prototype folder and type `/vibexray`. Ask for a browser run or build chat only if you want those steps.

### Codex

```bash
codex plugin marketplace add xmpuspus/vibexray
codex plugin add vibexray@vibexray
```

Open the prototype and ask Codex to “x-ray this prototype”. The [skill](https://github.com/xmpuspus/vibexray/blob/main/skills/vibexray/SKILL.md) includes its own copy of the scanner.

### Command line

Use `pipx install vibexray` or `python3 -m pip install vibexray` in a virtual environment. The static scanner needs only Python. The command line can import a saved review. It does not call an AI service.

For screenshots, install the optional browser tools in the same environment.

```bash
python3 -m pip install 'vibexray[run]'
python3 -m playwright install chromium
vibexray scan ./my-prototype --run --open
```

The app run executes project code on your computer. Only use it with trusted projects. JavaScript apps also need Node and the package manager for the project.

## Read the report

The scan writes three files in `./vibexray-report`. Choose a different folder with `--out DIR`.

| File | Who uses it | What to look for |
|---|---|---|
| `report.html` | Product manager | Which steps ran, decisions, evidence, file labels, project setup and optional screenshots |
| `handoff.md` | Engineer and coding agent | First checks, open questions, findings with fixes, checked quotes and the file list |
| `vibexray.json` | Tools | Source snapshot, skipped entries, manifests, review counts, findings and observations |

### Record decisions before you hand off

Select a question under **Decisions**. Follow its source link to check the code. Enter an answer or leave it open. You can switch questions without losing your work.

Choose **Preview handoff** to read the Markdown. Choose **Download handoff** to save `handoff-with-decisions.md`. It includes the full handoff, each question, its source and any answer you entered.

Answers stay in the tab. Download before you close or reload it. The original files stay unchanged. Keep private data out of answers and inspect the download before sharing it.

<p align="center"><img src="https://raw.githubusercontent.com/xmpuspus/vibexray/main/docs/media/decisions.gif" alt="The PM records who confirms the callback, leaves five questions open and downloads the Markdown handoff." width="960"></p>

### Check the evidence

Start with **Check first**. It links up to three priority findings to the code and suggests how to check behavior. In longer lists, search by path or text and filter by priority.

The demo shows 22 findings across six of 11 scanned files. Two files have both demo and risk findings. The priority counts add up to 22.

The **File map** groups files by suggested action. Choose a row to see its files. Even a file under Keep can have problems.

| Label | Suggested action |
|---|---|
| Keep | Check the behavior before reuse. The scan suggests no change. |
| Rewrite | Rebuild the behavior. |
| Replace demo code | Replace the simulated behavior and keep unrelated code. |
| Check | Ask a person to inspect the file. |

[Watch the file list](https://raw.githubusercontent.com/xmpuspus/vibexray/main/docs/media/parts.gif) · [Inspect sample data](https://raw.githubusercontent.com/xmpuspus/vibexray/main/docs/media/fake.gif) · [Filter risks](https://raw.githubusercontent.com/xmpuspus/vibexray/main/docs/media/risks.gif)

**Project setup** lists supported root and nested manifests, recognized frameworks, script names and test tools. A manifest does not prove that a command works. A browser run visits up to eight pages and records screenshots, inputs, buttons and errors. It does not submit forms or check that a save persists.

[Watch the browser results for a second support bot](https://raw.githubusercontent.com/xmpuspus/vibexray/main/docs/media/app.gif)

## Compare scans

Save the first report, change the prototype, then scan again. Use the same options and review process on both runs.

```bash
vibexray scan ./my-prototype --out before
# Change the prototype here.
vibexray scan ./my-prototype --out after
vibexray compare before after
vibexray compare before after --json --fail-on-new high
```

The comparison lists new findings, recurring findings, priority changes and findings the later scan did not report. Moving a line within a file can preserve a match. Renaming a file or changing the quoted text can produce a new finding. A missing match alone cannot confirm a fix.

The optional threshold returns exit code 1 for a new finding at or above that priority. A priority change alone does not trigger it. Invalid input returns 2. A successful comparison otherwise returns 0.

The recording below compares the same code before and after importing a real review. The warning explains why the two reports differ.

<p align="center"><img src="https://raw.githubusercontent.com/xmpuspus/vibexray/main/docs/media/cli.gif" alt="The CLI scans a support bot, imports a review and compares it with the rules-only scan." width="900"></p>

## Command reference

```text
vibexray scan PATH [--out DIR] [--run | --no-run] [--history | --no-history] [--open] [--json]
vibexray review REPORT_DIR [--input review.json]
vibexray compare BEFORE AFTER [--json] [--fail-on-new high|medium|low]
vibexray rules
vibexray --version
```

- `--run` starts the app in a temporary copy. `--no-run` explicitly skips it.
- `--history` includes local Claude Code and Codex prompts for the folder. `--no-history` explicitly skips them.
- `--open` opens the report in your browser. `--json` prints the scan or comparison as JSON.
- `review` reads `REPORT_DIR/review.json` by default. Repeating it replaces the earlier review. Check `review-result.json` for dropped entries and reasons.
- `compare` accepts two report folders or two paths to their JSON files. You can mix both forms.

See the [handoff guide](https://github.com/xmpuspus/vibexray/blob/main/docs/handoff.md) for the JSON fields, import checks and troubleshooting.

## Measured results

The historical test used 19 unseen prototypes at commit `587a03a`. Each host ran three times per project. The metrics measure overlap with hand labels. They do not measure production readiness.

| Method | Labeled problems found | Findings matching a label |
|---|---:|---:|
| Claude Code with rules | 53% | 75% |
| Codex with rules | 48% | 76% |
| Rules alone | 5% | 37% |

All 114 sessions produced a review. The citation check accepted 3,286 entries. A matching quote shows where the code came from. An engineer still needs to check the conclusion.

Version 0.2.0 adds checks for bundled business records and simulated model providers. On the 42 tuning projects, the rules found 75 of 730 scored labels, up from 71. Those projects informed the changes. We did not repeat the sealed AI test.

[Benchmark method](https://github.com/xmpuspus/vibexray/blob/main/docs/benchmark.md) · [Historical results](https://github.com/xmpuspus/vibexray/tree/main/docs/results/sealed-1) · [Comparison and tuning data](https://github.com/xmpuspus/vibexray/blob/main/docs/comparison.md)

## Privacy and limits

The local scanner skips symlinks, generated folders and files over 400,000 bytes. It can read environment files. It masks recognized key shapes, but reports can still contain private source text, paths, prompts and screenshots. Check all files before sharing them.

The optional app run omits environment files from the copy and uses a clean process environment. Package installs use `--ignore-scripts`. The app itself can access local resources and the network. A temporary copy does not isolate it from your computer. An agent review uses your Claude Code or Codex session under that service's terms.

## Development

```bash
uv sync --locked --extra dev
uv run playwright install chromium
make corpus
make bundle
make lint
make test
make e2e
```

The end-to-end suite runs pinned apps in temporary copies. The [recording guide](https://github.com/xmpuspus/vibexray/blob/main/docs/handoff.md#record-the-demos) explains how to reproduce each GIF.

[Contributing](https://github.com/xmpuspus/vibexray/blob/main/CONTRIBUTING.md) · [MIT license](https://github.com/xmpuspus/vibexray/blob/main/LICENSE)
