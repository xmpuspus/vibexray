# Security policy

## Report a vulnerability

Open a private security advisory on the [GitHub repository](https://github.com/xmpuspus/vibexray/security/advisories/new). Do not open a public issue for a vulnerability.

Include the version, the command you ran, and the steps to repeat the problem. You get a reply within 7 days.

## Supported versions

Only the latest release gets fixes.

## What the tool does with your code

- The default scan reads local files and writes a report. It does not run the prototype or send source over the network.
- Use `--history` to include local build prompts. Agent reviews use your Claude Code or Codex session.
- Use `--run` only with projects you trust. It starts code in a temporary copy with a clean environment. Package installs use `--ignore-scripts`. A running app can still access the network and local resources.
- The scanner masks recognized key patterns. Review the report, downloaded handoff and screenshots for private data before you share them.
