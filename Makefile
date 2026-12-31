.PHONY: install lint fmt test e2e browser corpus bundle check demo demo-report gif feature-gifs app-gif cli-gif showcase clean

PY ?= uv run

install:
	uv venv
	uv pip install -e ".[dev]"
	$(PY) playwright install chromium

lint:
	$(PY) ruff check .
	$(PY) ruff format --check .

fmt:
	$(PY) ruff check --fix .
	$(PY) ruff format .

test:
	$(PY) pytest -q -m "not corpus and not browser"

corpus:
	$(PY) python scripts/fetch_corpus.py

e2e:
	$(PY) pytest -q -m "corpus or browser"

bundle:
	$(PY) python scripts/bundle_skill.py

check: lint test e2e
	claude plugin validate .

# Real recordings only. See the header of docs/hero.tape before you record.
demo:
	scripts/bootstrap-demo.sh
	vhs docs/hero.tape
	$(PY) python scripts/video_to_gif.py tmp/hero/hero.mp4 docs/media/hero.gif --trim-tail --seconds 35 --hold 10 --width 1100

# A real saved review and its matching source files ship with the tests.
demo-report:
	$(PY) vibexray scan tests/fixtures/review/Snodrod__ai-support-agent --out tmp/hero/report
	$(PY) vibexray review tmp/hero/report --input tests/fixtures/review/review.json

gif: demo-report
	$(PY) python scripts/record_report.py tmp/hero/report/report.html docs/media/report.gif

# One GIF per report section, from the same report as `make gif`.
feature-gifs: demo-report
	set -e; for s in decisions parts fake risks; do \
		$(PY) python scripts/record_report.py tmp/hero/report/report.html docs/media/$$s.gif --section $$s; \
	done

# This separate recording runs a pinned Next.js app in a temporary copy.
app-gif:
	$(PY) vibexray scan .cache/corpus/ai-customer-support-agent --run --out tmp/hero/app
	$(PY) python scripts/record_report.py tmp/hero/app/report.html docs/media/app.gif --section app

# A square GIF for a LinkedIn post: title card, each report section with a caption, install card.
showcase: demo-report
	$(PY) --with pillow python scripts/record_showcase.py tmp/hero/report/report.html

# The command line demo uses the same reviewed fixture.
cli-gif:
	mkdir -p tmp/cli
	vhs docs/cli.tape
	$(PY) python scripts/video_to_gif.py tmp/cli/cli.mp4 docs/media/cli.gif --hold 3 --width 1100

clean:
	rm -rf dist build .pytest_cache .ruff_cache vibexray-report tmp
