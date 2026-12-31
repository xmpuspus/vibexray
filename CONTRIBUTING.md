# Contributing

## Set up

```bash
uv sync --locked --extra dev
uv run playwright install chromium
make corpus
```

## Check your change

Run these commands before you open a pull request.

```bash
make bundle
make lint
make test
make e2e
```

The end-to-end suite starts pinned public apps in temporary copies. The [handoff guide](docs/handoff.md) covers the demo recordings and the installed CLI check.

## Rules

- Run `make bundle` after any change in `src/`. A test fails if the bundled copy is stale.
- Write tests against real code from public prototype repos. Do not write made-up fixtures.
- Never edit a hand label in `tests/corpus/labels/` to make a test pass.
- Every finding must show a file and a line from the scanned repo.
- Write prose in short sentences. Use the active voice.

## Commits

- Write one plain sentence as the subject.
- Give the cause, the fix, and the proof in the body.
