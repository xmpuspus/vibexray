# What a prototype handoff needs

A product manager needs to record a decision next to the code that raised it. The engineer needs to see which assumptions to check and which findings appeared since the last scan. These two tasks drove the 0.2 release.

## Several tools already write handoffs

We read the published documentation on 31 December 2026. This comparison covers documented workflows. We did not run a head-to-head accuracy test.

| Tool | What its documentation describes | How that shaped vibexray |
|---|---|---|
| [vibe2prod](https://github.com/holger1411/vibe2prod) | A local build and browser audit, reports for two audiences and an agent handoff | Show which pages a browser visited and which actions still need testing. |
| [SystemAudit](https://systemaudit.dev/) | Source locations, scope counts and repeat scans | Show exclusions and compare scans. |
| [Product Engineering](https://github.com/phuryn/product-engineering) | Shipping documents for an existing app | List the project setup alongside the decisions and evidence. |
| [Repomix](https://repomix.com/guide/usage) | Repository context for an AI, including optional Git changes | Give the next engineer the relevant lines and distinguish recurring findings from new ones. |
| [SonarQube](https://docs.sonarsource.com/sonarqube-server/10.7/core-concepts/clean-as-you-code/about-new-code) | Quality checks that focus on changes since a baseline | Let a team choose whether new findings should stop its local checks. |

The [2026 Stack Overflow Developer Survey](https://survey.stackoverflow.co/2026/knowledge) reports that 79% of respondents rated source attribution important or very important when deciding whether to trust AI answers. That measures a preference. It says little about scanner accuracy.

## The pinned corpus exposed gaps

The [corpus](../tests/corpus/README.md) includes 42 public projects. We used the tuning split to find gaps in the reports.

Fourteen repos contain a nested `package.json`. The voice agent declares its web stack under `apps/web` and Python packages under `services/api`. A root-only scan missed that split. The setup section now shows each supported manifest and its declared tools.

The appointment agent has a file called `src/config/specialties.ts`. Matching the letters `spec` anywhere in a path hid it from the file list. The scanner now checks test path boundaries.

The historical rules-only test found 27 of 493 scored labels across 19 projects. An unflagged file still needs review. The report now shows whether an agent supplied a review and whether the app ran.

Reviewing changed code could combine older rule findings with new citations. The import checks the paths and text from the scan. A source change needs another scan.

The original HTML asked questions without capturing answers. The current report exports a complete Markdown handoff with answers and open items. An engineer can compare the next scan against the earlier report.

## Two checks improved the tuning result

| Rules on the same 42 pinned revisions | Scored labels found | Findings matching a label |
|---|---:|---:|
| 0.1.1 | 71 / 730 (9.7%) | 134 / 286 (46.9%) |
| 0.2.0 | 75 / 730 (10.3%) | 138 / 290 (47.6%) |

The new checks flag local business records and simulated model providers for review. Four new findings in reviewed files matched labels. A fifth, the mock default in the support bot, fell outside the files that labelers reviewed. A match measures overlap with a label. It does not prove that the app serves those records or uses that provider in production.

These are tuning results. The projects informed the changes. The [historical sealed results](results/sealed-1/) describe a separate run at commit `587a03a`. The [benchmark guide](benchmark.md) explains the scoring rules. Run `make corpus` and `uv run python scripts/score_rules.py tune` at either revision to repeat the tuning check.

## The same file can appear in two groups

The [recorded support bot](../tests/fixtures/review/) has 22 findings across six files. Adding the four files with demo findings to the four with risk findings would count two files twice. The report now gives the distinct count, with separate totals by priority.

The old strip gave small groups at least four pixels. The new file map shows the exact count beside each label. Each bar starts at zero and uses all mapped files as its scale. We followed the [UK Government Analysis Function chart guidance](https://analysisfunction.civilservice.gov.uk/policy-store/data-visualisation-charts/) and the [W3C guidance on color](https://www.w3.org/WAI/WCAG22/Understanding/use-of-color.html).

## Keyboard users can reach the links they reveal

On a phone, pressing Tab after opening More used to skip the new links. The button now comes before those links. Section jumps move focus. The report links an error to an answer only while the error applies.

We used the [WCAG 2.2 guidance on focus](https://www.w3.org/WAI/WCAG22/Understanding/focus-not-obscured-minimum.html), [reflow](https://www.w3.org/WAI/WCAG22/Understanding/reflow.html), [target size](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html) and [status messages](https://www.w3.org/WAI/WCAG22/Understanding/status-messages.html). The [GOV.UK textarea examples](https://design-system.service.gov.uk/components/textarea/) informed the labels and field guidance.

We chose 44 by 44 CSS pixels for the report controls. The [browser tests](../tests/test_report_browser.py) check the recorded review at 320, 375 and 1920 pixels. These checks cover specific tasks in Chromium. A full WCAG audit would cover more tasks and browsers.
