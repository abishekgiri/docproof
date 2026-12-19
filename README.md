# DocProof

A local research project investigating whether reviewers can catch more mathematical transcription errors in STEM documents at a fixed review workload.

Phase 2A locates candidate mathematical regions using local PDF text, layout and path evidence. It also supports inspection, rendering and positioned text extraction. No OCR, formula recognition, verification, accessibility assessment or certification. Use permitted inputs in a trusted local folder. The native worker has a timeout but no OS sandbox.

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

## Extract positioned text

From the project root after installation, generate 17 synthetic examples, record measurements and inspect the right-column-first example. Use a new run directory each time.

```sh
mkdir -p outputs
run=$(mktemp -d outputs/text.XXXXXXXX)
.venv/bin/python -m scripts.evaluate_text "$run"
pdf="$run/sources/columns.pdf"
.venv/bin/docproof extract "$pdf"
.venv/bin/docproof extract "$pdf" --page 1 --output "$run/text.json" --overlay "$run/boxes.png"
cmp "$run/columns.json" "$run/text.json"
```

Without --output, extract prints a small JSON summary. Full JSON includes raw text, native indices, glyph geometry when available, both orders, content observations and warnings. Omit --page for all pages. An overlay requires a single --page and uses the render DPI and pixel limits. Blue outlines mark character records, green indicates line candidates, burgundy numbers show inferred block order. Existing files are refused. Use separate new names. Both outputs are individually protected but a filesystem failure during the second write can leave the first file.

Text includes hidden material and can extend beyond the visible crop. Handle it like the original document. The default 20,000-record budget spans selected pages. Lower it with --max-chars or select a smaller subset by page. See [the text guide](docs/learning/text-extraction.md), [architecture](docs/architecture/prototype.md) and [measured results](docs/research/phase1b.md).

## Locate possible mathematics

Run from the project root after installation. Use an existing permitted PDF or generate the synthetic data once with `.venv/bin/python -m scripts.math_cases` if outputs/math-v1 is absent. Generation refuses an existing directory.

```sh
run=$(mktemp -d outputs/math-run.XXXXXXXX)
pdf=outputs/math-v1/stacks.pdf
.venv/bin/docproof localize "$pdf"
.venv/bin/docproof localize "$pdf" --page 1 --detector combined --output "$run/evidence.json" --overlay "$run/regions.png" --crops-dir "$run/crops"
```

Omit --page for all pages. --overlay requires a one-based page. --output saves full JSON instead of the brief summary. --crops-dir must be a new directory separate from other outputs. Each PNG is named by page and proposal ID. --detector accepts combined (default), baseline, symbols, typography or spatial. --padding is 0–128 image pixels (default 10). --max-candidates lowers the per-page limit of 100. Existing --max-chars, --max-pages, --max-bytes, --dpi and --max-pixels apply. Resolution affects rendered artifacts only. Zero candidates never establishes absence. All reports and crops can expose private content.

Read [the experiment](docs/research/phase2a.md), [annotation protocol](docs/research/math-annotation-guidelines.md), [literature](docs/research/math-localization-literature.md) and [learning guide](docs/learning/math-localization.md).

## Validate from the same directory

```sh
uv pip check
.venv/bin/python -m pytest -q
.venv/bin/ruff check .
.venv/bin/ruff format --check .
.venv/bin/mypy src tests scripts
```

See [setup](docs/setup.md), [learning notes](docs/learning/start.md), [decisions](DECISIONS.md), [research](docs/research/assessment.md), [architecture](docs/architecture/prototype.md), [accessibility](docs/standards/accessibility.md), [plan](PLANS.md), [roadmap](ROADMAP.md) and [progress](PROGRESS.md).
