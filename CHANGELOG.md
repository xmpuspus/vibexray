# Changelog

All notable changes to this project are in this file. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). The project follows [Semantic Versioning](https://semver.org/).

## [0.2.1] - 2026-12-31

- Select one question at a time and preview the Markdown before downloading it. Each decision includes its source.
- The report uses warm paper, green controls, serif headings and thinner file bars.
- Filters count findings even when one entry covers several locations.
- Questions distinguish callback bookings from return approvals and link to the relevant finding when two findings share a line.
- The new demo follows one callback from the cited code to the saved decision.

## [0.2.0] - 2026-12-31

### Changed

- Scans now start with local file checks. Add `--run` for a trusted app or `--history` for build prompts.
- Run a fresh scan before importing a review from 0.1.x. Imports now check the source snapshot.
- The handoff puts the first checks and PM decisions before the full file list.
- The report separates findings, distinct files and suggested actions. The label Replace demo code keeps its JSON value `throwaway`.

### Added

- Answer questions in the offline report and download a Markdown handoff with open items and decisions.
- Search findings, filter by priority and open the cited lines from a question.
- Use `vibexray compare` to track findings across scans and set an optional threshold for new findings.
- Inspect skipped entries, review counts, nested manifests, scripts and test tools.
- Check bundled business records and simulated AI providers with two new rules.
- Use the keyboard to skip to decisions and open findings. The report marks private answers and announces download requests.

### Fixed

- Repeated scans skip earlier report folders. Production files such as `specialties.ts` now appear in the file list.
- The Markdown handoff keeps checked quotes and line ranges. Matching screenshots keep distinct errors and status codes.

## [0.1.1] - 2026-10-05

### Changed

- The report drops its divider lines, top bar, footer, and label rows. Each finding reads as a title and one paragraph, with its file and line below.
- The report uses navy, steel blue, and one crimson accent.

## [0.1.0] - 2026-10-04

First release.

### Added

- The `vibexray` command line tool with the `scan`, `review`, and `rules` commands.
- 72 pattern rules for fake data, fake actions, open access, database rules, secrets, and AI tools.
- The app run. It starts the prototype in a temporary copy, visits up to 8 pages, and saves screenshots.
- The build-chat reader for Claude Code and Codex sessions of the scanned folder.
- The PM report (`report.html`), the engineer handoff (`handoff.md`), and `vibexray.json`.
- The AI review step. `vibexray review` keeps a host finding only if its quote is on the cited line.
- The Agent Skill in `skills/vibexray/`, with a bundled copy of the package and a launcher.
- Plugin manifests for Claude Code and Codex.

[0.2.1]: https://github.com/xmpuspus/vibexray/releases/tag/v0.2.1
[0.2.0]: https://github.com/xmpuspus/vibexray/releases/tag/v0.2.0
[0.1.1]: https://github.com/xmpuspus/vibexray/releases/tag/v0.1.1
[0.1.0]: https://github.com/xmpuspus/vibexray/releases/tag/v0.1.0
