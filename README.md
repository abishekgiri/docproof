# DocProof

**Trace a mathematical transcription back to the PDF it came from.**

DocProof is a local Python research toolkit for finding equations in PDFs, extracting image crops and studying where mathematical OCR goes wrong. It keeps the original page coordinates, image hashes, crop warnings and candidate LaTeX together so reviewers can investigate a suspicious symbol.

[Quick start](#quick-start) · [Recognition pilot](#what-the-pilot-found) · [Command guide](docs/cli.md) · [Research roadmap](ROADMAP.md)

![In the DocProof pilot, the PDF showed A minus B. The OCR model predicted A times B.](docs/assets/operator-example.svg)

In [pilot case `register-1`](docs/research/phase2b-results.json), the model turned a minus sign into a multiplication dot. It made the same mistake on a carefully prepared reference crop and an automatic crop. Both predictions looked plausible.

For a blind or low-vision reader using a transcription, that one symbol changes the problem. **Which source evidence helps a reviewer catch more errors in the same amount of time?**

## What you can do today

| Task | Evidence you get |
| --- | --- |
| Inspect and render a PDF | Document SHA-256, page dimensions, rotation and a reproducible PNG |
| Extract positioned text | Native character indices, glyph boxes, inferred reading order and overlays |
| Locate candidate equations | Inline and display regions, source links and reasons for each proposal |
| Compare crop boundaries | Fixed or adaptive margins, nearby characters and possible clipping or contamination |
| Try local mathematical OCR | Candidate LaTeX, token IDs, model revision, image hashes and timing |
| Convert and compare notation | Source spans, ordered trees, Presentation MathML and differences by role |
| Check a transcription against its PDF | Native symbols, crop warnings, role disagreements and reasons to review |
| Reproduce the experiments | Authored fixtures, frozen protocols, paired predictions and reviewed errors |

**Research status** · Recognition, conversion and source checks are experimental. Source fidelity and accessibility remain unverified. Formulas embedded in images or drawn entirely as paths can escape the PDF-native detector.

## Quick start

Tested on Apple Silicon macOS with Python 3.12 and [uv](https://docs.astral.sh/uv/getting-started/installation/). The demo uses a synthetic PDF with five equations. It needs no model weights, API key or TeX installation.

```sh
git clone https://github.com/abishekgiri/docproof.git
cd docproof
uv sync --locked --no-editable --reinstall-package docproof --python 3.12

# Generate the example files once. Existing outputs are protected.
test -d outputs/fixtures || .venv/bin/python -m scripts.fixtures
run=$(mktemp -d outputs/demo.XXXXXXXX)

.venv/bin/docproof localize outputs/fixtures/math.pdf \
  --page 1 --detector combined-v2 --adaptive \
  --overlay "$run/regions.png" --crops-dir "$run/crops" \
  --output "$run/evidence.json"

printf 'Demo saved in %s\n' "$run"
```

Start with **`regions.png`** to see the proposed boundaries. Compare **`crops/p1-c1.png`** with the first equation, then find `p1-c1` in **`evidence.json`** to inspect how DocProof chose the margins. The tested setup produced five crops.

### Optional CPU recognition

Follow the [isolated environment and model setup](docs/research/phase2b.md#commands) for the pinned Pix2Text MFR 1.5 model (about 120 MB). Then try a single formula from the demo, using its output directory as `run`.

```sh
.venv/bin/python -m docproof.recognize "$run/crops/p1-c1.png" \
  --model pix2text --output "$run/prediction.json"
```

The recognizer runs locally in a separate worker. A successful prediction carries the status `RECOGNIZED_UNVERIFIED`. The PDF commands work independently of the recognition environment.

## What the pilot found

We compared the same recognizer on two versions of each expression. The reference crop used inspected boundaries. The automatic crop used the detector output unchanged, including clipped symbols and extra content.

| Across 24 selected expressions | Reference crops | Automatic crops |
| --- | ---: | ---: |
| Crops available | 24/24 | 22/24 |
| Exact matches after conservative whitespace normalization | 10/24 | 8/22 |
| Judged faithful among available crops | 22/24 | 18/22 |
| Judged faithful including missed detections | 22/24 | 18/24 |

**Why the gap?** A nested fraction can be written several ways in LaTeX. A string comparison can reject a faithful transcription. In another example, clipping the bottom of a sum changed its lower limit from `j=0` to `1=0`. That single-character change earned a small edit distance despite changing the notation.

These are observations from 14 self-authored documents. The same coding agent prepared the cases and reviewed the predictions. Independent human review is pending. The sample cannot establish accuracy on other documents.

[Read the pilot report](docs/research/phase2b.md) · [Inspect all predictions](docs/research/phase2b-results.json) · [Explore the crop study](docs/research/phase2a1.md)

## Explore the project

| If you want to… | Start here |
| --- | --- |
| Learn how PDF coordinates and glyphs work | [PDF fundamentals](docs/learning/pdf.md) · [Text extraction](docs/learning/text-extraction.md) |
| Understand the detection rules | [Formula localization](docs/learning/math-localization.md) · [Adaptive cropping](docs/learning/adaptive-cropping.md) |
| Follow an image through the model | [Recognition walkthrough](docs/learning/math-recognition.md) · [Model selection](docs/research/math-recognition-literature.md) |
| Inspect or reproduce the research | [Architecture](docs/architecture/prototype.md) · [Evaluation protocol](docs/research/phase2b-protocol.md) · [Validation commands](docs/cli.md#validate-from-the-same-directory) |
| See what comes next | [Roadmap](ROADMAP.md) · [Accessibility goals](docs/standards/accessibility.md) · [Development history](PROGRESS.md) |

## Try a notation comparison

After setup, compare the two readings in the opening example. Both convert successfully. Check the operator at `root/item[1]` in the difference report.

```sh
work=$(mktemp -d)
printf '%s' 'A-B' > "$work/ref.tex"
printf '%s' 'A \cdot B' > "$work/pred.tex"
.venv/bin/python -m docproof.math_convert --input "$work/pred.tex" --mathml-output "$work/pred.mml"
.venv/bin/python -m docproof.math_compare --reference "$work/ref.tex" --candidate "$work/pred.tex"
```

The [Phase 3 replay](docs/research/phase3.md) converted 45 of 46 predictions. It distinguished 34 of 34 synthetic changes and matched 16 of 18 formatting controls. [Learn how the parser works](docs/learning/math-representation.md) or check the [supported syntax](docs/research/supported-math-grammar.md). No model or TeX installation is needed for these commands.

## Can the PDF help catch OCR errors?

A fraction with its numerator and denominator swapped still contains all the same symbols. DocProof compares their positions relative to a source bar, without supplying the answer to the verifier.

The [Phase 4 study](docs/research/phase4.md) explicitly detected **67 of 68** deliberate changes on narrowly supported layouts. The harder automatic-crop pilot exposed a limitation. The combined checks withheld all 22 predictions and explicitly flagged none of the three critical errors. A fourth prediction was ambiguous and received no credit in the archived score. See the [label audit](docs/research/phase4-result-audit.md). That leaves every case for human review.

[Run the experiment](docs/research/phase4.md#replay) · [Learn the algorithms](docs/learning/verification-engine.md) · [Inspect the failures](docs/research/verification-error-taxonomy.md)

## Try the local review workflow

The [Phase 5 guide](docs/research/phase5.md) walks through the minus-sign example. Inspect the page, compare a candidate with native PDF symbols, validate a correction and save a separate decision. Export an experimental HTML draft with native MathML and links to the original regions. A supplied reading map supports two controlled pages. Seven other pages stay explicitly partial.

The examples use simulated records. Independent correctness, time savings and screen-reader usability remain open questions. See the [accessibility checks](docs/research/accessibility-test-matrix.md) and [study design](docs/research/human-review-study-protocol.md).

## External evaluation

In the [Phase 6A benchmark](docs/research/phase6a.md), 38 of 177 agent-marked regions matched at IoU 0.50. None of the matched automatic crops passed the full verification policy. The study uses external documents with provisional labels. Human usefulness and screen-reader navigation are still open questions. See the [evidence matrix](docs/research/research-claim-evidence-matrix.md).

## Safety and privacy

Use permitted documents in a trusted local folder. Extracted text can include hidden content. Treat images and JSON reports as sensitive as the original PDF. Workers have timeouts and input limits but lack a complete operating-system sandbox. Never compile generated LaTeX without appropriate isolation.

## Help improve DocProof

Found a formula that loses an exponent, merges with prose or changes a symbol? [Open an issue](https://github.com/abishekgiri/docproof/issues/new) with a small self-authored example, the command you ran and the result you expected. Keep private documents and identifying details out of public issues.

If you’re interested in reproducible math OCR and accessible STEM documents, **star DocProof** to bookmark the project.

### Technical feasibility update

The [Phase 6A.1 evaluation](docs/research/phase6a1.md) found no additional errors through visual alignment beyond a simple syntax check. Only one provisionally incorrect expression could be rendered. Work on this approach has stopped.

[Final research summary and recovery instructions](docs/research/final-research-summary.md) · Research closed after Phase 6A.1 with the NO-GO decision approved.
