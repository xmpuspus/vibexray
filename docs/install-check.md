# Plugin checks for vibexray 0.2.1

On 31 December 2026 we checked a clean archive of the repository with Claude Code 2.1.358 and codex-cli 0.180.0-alpha.5.1. The tests used a local marketplace. They did not cover Cowork or installing directly from GitHub.

## Claude Code recognized the skill

`claude plugin validate` found `vibexray:vibexray` and passed with one warning. Claude Code ignores the root `CLAUDE.md` as plugin context. That file points contributors to the repository guide. The [skill](../skills/vibexray/SKILL.md) has the instructions for running a scan.

## Codex installed and enabled version 0.2.1

We used a temporary `CODEX_HOME` outside the plugin source. Keeping these folders separate avoids copying the cache into itself. Codex listed `vibexray@vibexray` as installed and enabled. The cached launcher printed `vibexray 0.2.1`.

Run these commands from the repository root. Each run creates a fresh directory.

```bash
mkdir -p tmp
scratch="$(mktemp -d "$PWD/tmp/plugin-check.XXXXXX")"
mkdir "$scratch/source" "$scratch/codex"
git archive HEAD | tar -x -C "$scratch/source"
claude plugin validate "$scratch/source"
(
  export CODEX_HOME="$scratch/codex"
  codex plugin marketplace add "$scratch/source"
  codex plugin add vibexray@vibexray
  codex plugin list
  python3 "$CODEX_HOME/plugins/cache/vibexray/vibexray/0.2.1/skills/vibexray/scripts/run_vibexray.py" --version
)
```
