# DocProof

A local research project investigating whether reviewers can catch more mathematical transcription errors in STEM documents at a fixed review workload.

Phase 1A inspects local PDFs and renders one selected page. No text or equation extraction, verification, accessibility assessment or certification. Use permitted inputs in a trusted local folder. The native worker has a timeout but no OS sandbox.

## Run on macOS

From the repository root with Python 3.12 and [uv](https://docs.astral.sh/uv/getting-started/installation/) installed, run the following. The first sync may download packages. Activation is unnecessary.

```sh
uv sync --locked --no-editable --reinstall-package docproof --python 3.12
.venv/bin/docproof
.venv/bin/docproof --help
.venv/bin/docproof --version
```

## Try a local example

On a fresh checkout run `.venv/bin/python -m scripts.fixtures` once from the root. Skip generation if outputs/fixtures already exists. The generator refuses to overwrite files. Create a new directory for each run.

```sh
mkdir -p outputs
run=$(mktemp -d outputs/run.XXXXXXXX)
.venv/bin/docproof inspect outputs/fixtures/math.pdf
.venv/bin/docproof inspect outputs/fixtures/math.pdf --output "$run/document.json"
.venv/bin/docproof render outputs/fixtures/math.pdf --page 1 --dpi 144 --output "$run/page.png"
```

Inspect writes JSON to stdout or a new file. Render writes only the selected PNG to a new file and prints render evidence to stdout. Avoid shell redirects to existing paths because the shell can truncate them before the command starts. Use local filesystems that support hard links. Do not share outputs containing private filenames or page content.

Both accept `--max-pages` (20) and `--max-bytes` (20,000,000). Render requires a one-based page and accepts `--dpi` (144) and `--max-pixels` (16,000,000). Exit codes are 0 for success, 1 for processing or output errors and 2 for argument errors. See [PDF fundamentals](docs/learning/pdf.md) and [evidence schema](docs/architecture/prototype.md).

## Validate from the same directory

```sh
uv pip check
.venv/bin/python -m pytest -q
.venv/bin/ruff check .
.venv/bin/ruff format --check .
.venv/bin/mypy src tests scripts
```

See [setup](docs/setup.md), [learning notes](docs/learning/start.md), [decisions](DECISIONS.md), [research](docs/research/assessment.md), [architecture](docs/architecture/prototype.md), [accessibility](docs/standards/accessibility.md), [plan](PLANS.md), [roadmap](ROADMAP.md) and [progress](PROGRESS.md).
