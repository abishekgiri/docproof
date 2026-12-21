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

## Phase 2A.1 experimental crops

The original default remains combined-v1. Add --detector combined-v2 to opt into revised grouping. Add --adaptive to either combined detector to request scaled margins instead of --padding. Ask for crops or an overlay to trigger crop planning. These options use schema 2.1. No status establishes transcription quality. Use manually checked references for any later recognition study.

```sh
mkdir -p outputs
run=$(mktemp -d outputs/adaptive.XXXXXXXX)
.venv/bin/python -m scripts.corpus "$run/pages"
.venv/bin/docproof localize "$run/pages/lecture.pdf" --page 1 --detector combined-v2 --adaptive --output "$run/page.json" --overlay "$run/page.png" --crops-dir "$run/crops"
```

The optional fixture step needs local pdfLaTeX with amsmath, amssymb, geometry and xcolor. Skip it if using an existing permitted PDF. Compile only the supplied trusted source. See [the full replay and decision](docs/research/phase2a1.md), [research](docs/research/localization-robustness-literature.md) and [worked examples](docs/learning/adaptive-cropping.md).

## Experimental mathematical recognition · Phase 2B

The frozen PDF CLI describes its original scope. Recognition runs separately through an optional local CPU worker. Follow [the setup, validation and replay instructions](docs/research/phase2b.md) first. After setup, from the repository root, use a permitted single-expression PNG.

~~~sh
.venv/bin/python -m docproof.recognize path/to/formula.png --model pix2text
~~~

Add --output with a new JSON path for evidence. --python and --model-dir select a trusted optional interpreter and pinned artifact folder. No model download on startup. A prediction is an unverified candidate. Never execute generated TeX. Use [the learning guide](docs/learning/math-recognition.md) and [reviewed pilot records](docs/research/phase2b-results.json) to understand the limitations.
