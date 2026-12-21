# Phase 2A.1 handoff · localization robustness

**Decision B. Stop for review.** Automatic crops failed the preregistered gate. Request approval only for a small recognition comparison led by manually checked reference regions. The measured reduction in adjacent content did not restore missing exponents, bars or continuations. No model was run. No claim of verification, accessibility certification, novelty or deployment readiness follows.

## What changed and why

The [historical study](phase2a.md) replayed before implementation on clean main at d606f78. All eight frozen digests matched, 79 tests passed and the Downloads blueprint SHA-256 matched the [original record](assessment.md). Reproduced 14 documents with 110 labels including 80 development and 30 then held. Recomputed every mode and compared the page records. Only latency fields changed. Development combined matched 76/80 at .50 and 35/80 at .75. Historical held combined matched 29/30 predictions and references at .50 (96.67% precision and recall), 28/28 supported, 12/30 at .75, 29/30 complete overall, 7/7 parts, 11/29 nonmember intersections and 43.43% mean excess. All 527 development and source artifacts outside timing records reproduced exactly. Both old splits are now development material.

For the 41 development and 17 historical held matches failing .75, unioned selected nonspace character boxes and linked paths. Mean IoU of that union against nominal envelopes was .705 and .697. All 58 unions fit the saved crops. 40/41 and 16/17 were identical to the detection box. None linked a path. The stacks fraction visibly includes the rule while workbook p1-c1 admits a comma and leading prose fragment. These checks support a convention mismatch and a real isolation problem. They cannot establish complete membership. The v1 floor and nominal advances differ from rendered ink. Keep historical scores separate. The comparison below applies the same new ink convention even to A. Never attribute the difference between historical and new percentages to the algorithm alone.

[Protocol](math-annotation-guidelines-v2.md) · [family manifest](math-split-v2.json) · [freeze](phase2a1-freeze.sha256) · [measured records](phase2a1-results.json) · [literature, rights and candidate review](localization-robustness-literature.md) · [computer science guide](../learning/adaptive-cropping.md).

## Data and freeze history

20 original one-page documents in 16 authored families. 12 local pdfLaTeX pages with Computer Modern and eight ReportLab pages including rotated, cropped, path, raster and negative examples. Of 171 expressions, 83 inline, 88 display and 37 complex. Development has nine documents in eight families with 77 labels, 49 inline and 14 complex. Final has 11 documents in eight disjoint families with 94 labels, 34 inline and 23 complex. One negative each. Two related papers share a final family, three stress panels share another. One agent authored pages, masks, detector and visual review. This is neither independent annotation nor an external validation sample. Shared notation and generator habits may leak across families. Long pages, realistic prose density and actual scan coverage remain untested. No external observations. The rights and native-format screen ruled out importing the four reviewed benchmarks within scope.

Each formula has a logical author-selected grouping and an isolated 144 DPI mask. Tags denote selected components. Rectangles use original PDF coordinates. Blue and red reference previews outline isolated runs and parts. The scored expression is their union. The separate detector input has no mask pages. Repaired incorrect Symbol font characters during reference inspection before freezing. The manifest and protocol were hashed before detector work. Initial manifest SHA-256 fbfc0c32bceb4bb6fd113151f1ddc67a7623f66c9410925839f23c82c89eae65.

The first final A run aborted on poster before complete scoring. ReportLab wrote a two-coordinate CropBox. Preserved the rejected source, partial run and hash list locally in outputs/ink2 and outputs/final21. Corrected only the generator to supply [0,0,720,560]. Compared regenerated annotations. All boxes, memberships, tags, splits and 19 other PDFs unchanged. Only poster source and linked hashes changed. Refroze manifest 17a64037d5558acc1ce466896c2c61557b01ee1cee6979f1c9eacf50a76e6fbf. No detector, criteria or evaluation changes. Replayed development, then completed one full final comparison. A later formatting-only blank line in the NetworkX stub changed its digest. The preformat list is saved locally in outputs/final23/preformat.sha256. The checked-in list reflects the formatted stub. report21.py is a separate post-run audit. Clean replay was solely for reproducibility. Retire final families from future model selection.

## Method

A and B start with the unchanged combined-v1 threshold 3 and spatial rules. C and D use refine.py on the same evidence. Named ranges with upright identifier patterns and no positive math context are suppressed. Italic or uncertain subtraction survives with a warning. Old directory now has zero proposals. Development register retains both italic differences. A place name alone cannot establish meaning.

Use native boxes for single glyphs, recover contextual CMMI variables, join inner fraction rows and small rules and propose groups around tall CMEX runs, including misencoded operators. Grow horizontally up to three passes across layout blocks with the vertical band fixed. Retain seed links. A suffix resembling an attached number can also be a function argument. Keep it uncertain. Details and limitations in [schema 2.1](../architecture/prototype.md).

A and C use fixed 10 pixels. B and D scale by dimensions, median em, DPI and row count. Reduce each side for nearby characters while guarding uncertain smaller runs. Preserve candidate pixels even if a neighbor overlaps. Shapes generate warnings. This cannot recover detached members reliably. Match before padding. No predictions change between padding variants.

The bounded NetworkX solver uses cardinality first then exact sums of represented IoUs then lexical pair preference. Up to 100 × 200 edges, cubic in total nodes with integer arithmetic overhead. Identical to the original pairs on 200 seeded small cases plus explicit tie, cardinality and weight checks. Rounded floating sums may differ on near-ties. Three-run median milliseconds at .50 on equal ten-unit boxes spaced 20 units apart versus coincident boxes were 1.81 and 28.69 at 30, 19.41 and 1248.52 at 100. Every run returned identity. Research only.

## Results

Fixed points, no AP. Each row uses all predictions and includes unsupported misses. Supported precision has the same numerator here because no unsupported label matched. Raw per-page pair indices in JSON are zero-based. Missing counter keys mean zero. Undefined ratios are null.

|Split and modes|IoU|TP / FP / FN|Precision|Overall recall|F1|Supported recall|
|---|---|---|---|---|---|---|
|Dev A/B|.50|68 / 20 / 9|77.27%|88.31%|82.42%|68/77|
|Dev A/B|.75|66 / 22 / 11|75.00%|85.71%|80.00%|66/77|
|Dev C/D|.50|77 / 0 / 0|100%|100%|100%|77/77|
|Dev C/D|.75|76 / 1 / 1|98.70%|98.70%|98.70%|76/77|
|Final A/B|.50|72 / 24 / 22|75.00%|76.60%|75.79%|72/91 = 79.12%|
|Final A/B|.75|68 / 28 / 26|70.83%|72.34%|71.58%|68/91 = 74.73%|
|Final C/D|.50|81 / 7 / 13|92.05%|86.17%|89.01%|81/91 = 89.01%|
|Final C/D|.75|74 / 14 / 20|84.09%|78.72%|81.32%|74/91 = 81.32%|

At .50, inline stayed 29/34, display increased from 43/60 to 52/60 and complex from 10/23 to 19/23. At .75 these were 29/34 both, 39/60 to 45/60 and 9/23 to 15/23. No duplicates at either threshold. False positives per page at .50 fell from 24/11 to 7/11, and from 1 to 0 on the one final negative. The development negative fell from 3 to 0. No sensitivity estimate for negative pages from these two examples.

|Final .50|Generated matches|Complete|Overall complete|Critical retained|Character proxy|Number|Other formula|Mean excess|Total CLI ms|Bytes|
|---|---|---|---|---|---|---|---|---|---|---|
|A|72|65/72|65/94|30/45|40/72|3|7|54.06%|2006.35|1406126|
|B|72|65/72|65/94|30/45|6/72|1|2|42.18%|2021.36|1383278|
|C|81|71/81|71/94|35/45|48/81|3|12|51.68%|2041.42|1381627|
|D|81|71/81|71/94|35/45|10/81|1|4|40.47%|2067.10|1374126|

No generation failures or table border hits. A/B lost six parts on matches and nine through misses. C/D lost seven on matches and three through misses. Development A/B complete 66/68 with 3/5 parts and proxy 61 to 13. C/D complete 77/77 with 5/5 parts and proxy 69 to 15. D final proxy improved by 38/81 or 46.91 percentage points versus C. The strict scores do not establish complete crops.

Timing includes child CLI startup, overlay, crops and file writes once per page. Output sizes include JSON, overlay and PNGs only. Final macOS child high-water observation 61,882,368 bytes across runs, no per-mode attribution or guarantee of capturing the whole worker tree. Timings and RSS are machine specific.

## Visual review and limitations

On the predefined final sample sheet I counted clear unrelated strokes in 8/25 A crops and 1/29 D crops. For A these were chains c1, energy c1 and c3, errata c3, glossary c1 and c3, quadrature c3 and c1. Three more had uncertain edge traces in errata c2, quadrature c4 and switching c1. For D the nested fraction in quadrature c5 had ink from above. Partial own scripts or limits count as truncation. Selection includes known proxy hits and is not paired across detectors. Single-agent visual judgment, no inter-rater agreement. No clear header, footer, decorative or table intrusion in this sample. No systematic semantic classifier for these categories. Check prose and punctuation visually. The remaining D equation-number overlap was on chains. Native membership can both hide absorbed tags and flag legitimate mathematical marks.

Post hoc, comparing saved pixels with fresh page slices confirmed identical RGB on generated matches. Outside the reference rectangle, 43/81 C crops and 8/81 D crops contained nonwhite pixels. For D, 55 of 141,142 outside pixels were nonwhite, leaving 141,087 white. Thin marks can matter. This test misses intruders inside the rectangle. See review/paired.png for same-label comparisons and review/NAME.png for overlays. Blue proposals, green references, purple critical parts, orange nonmembers, red misses or false positives. Colored outlines may occlude each other.

D missed one expression in chains, three in energy, three in glossary and two each in lab, poster and slides. No .50 misses elsewhere. The three panels each lost a matrix and one unsupported formula. Image-only 0/2 and vector-only 0/1. Remaining errors include standalone variables, short products, a fragmented derivation and an attached number. Seven FP include orphan lower limits, split aligned rows and an equation with a number. Ten matched incompletes include the three clipped exponents, three short radical roofs, lower limits in chains, errata and quadrature, and the third switching row. Seven of those ten fail to contain an annotated sentinel. Adaptive padding left the same aggregate retention as fixed.

D records 60 ambiguous, 14 possible contamination and 14 preliminary ready among 88. Nine incomplete matches had contamination warnings and one was ambiguous. No incomplete ready matches, but only four marked parts occurred in those 14 matched ready crops. No clean bill of health. For example D lab p1-c1 records the following subset.

```json
{"box":[82.52200317382812,444.7659912109375,145.31199645996094,457.1679992675781],
 "crop":{"requested":[13,8,13,8],"actual":[13,8,13,8],"pixels":[152,662,304,702],
 "interference":[["char",13]],"status":"POSSIBLE_CONTAMINATION"}}
```

Character 13 is a displaced exponent. It did not reduce the margin but the requested crop already cut through it. Check D energy p1-c5 for the converse case where reducing two margins removes adjacent strokes.

### Gate and uncertainty

Supported .50 precision passed 80%. Recall failed 90% by one match. Strict supported recall passed 70%. Matched complete 87.65% failed 98%. Critical retention 77.78% failed 95%. No unexplained ready critical losses observed. Proxy 12.35% passed 15% and the reduction passed five points. Visual review completed. One family accounts for nine of ten missing sentinels. A post hoc leave-one-family-out sensitivity check across eight final families gave supported .50 recall 87.65–91.55%, precision 90.00–95.59%, matched complete 85.51–93.65% and critical retention 75.61–88.89%. These are ranges under removal, not confidence intervals. Observations within families are correlated.

## Proposed next decision

After separate approval select 24 permitted, independently checked expressions spanning inline, display and complex cases. Include failures and freeze the inventory. Have a reviewer check full context and faithful reference transcription. Use identical resolution and a documented white guard around reviewed crops. Compare a pinned local Pix2Text MFR ONNX candidate and, only if feasible after license and CPU checks, UniMERNet tiny or Docling CodeFormulaV2. Run each on the reference and the saved automatic crop without an extra localization pass. Record absent crops as end-to-end losses. Preserve warnings and report paired wins, shared failures, exact and normalized transcription, missing critical symbols, cold/warm time and memory. Separate recognition-only errors from those introduced by automatic cropping. No model selection on these final labels. No further custom-detector cycle recommended.

## Reproduce from the repository root

On the tested arm64 Mac with Python 3.12.7, uv, TeX Live 2026 and pdfTeX 1.40.29, use the commands below. System TeX is outside uv.lock. Different fonts or engine versions may invalidate the manifest. Investigate differences, never regenerate the committed manifest to bypass a check. No TeX is needed for ordinary CLI use or tests. For historical reproduction follow [Phase 2A](phase2a.md) in a clean source copy.

```sh
set -e
uv sync --locked --no-editable --reinstall-package docproof --python 3.12
uv pip check
.venv/bin/python -m pytest -q
.venv/bin/python -m pytest -q -k test_transform
.venv/bin/ruff check .
.venv/bin/ruff format --check .
.venv/bin/mypy src tests scripts
git diff --check
shasum -a 256 -c docs/research/phase2a-freeze.sha256
shasum -a 256 -c docs/research/phase2a1-freeze.sha256
mkdir -p outputs
run=$(mktemp -d outputs/replay.XXXXXXXX)
.venv/bin/python -m scripts.corpus "$run/pages"
cmp "$run/pages/manifest.json" docs/research/math-split-v2.json
for split in dev final
do
  .venv/bin/python -m scripts.robustness "$run/pages" "$run/$split" "$split"
  .venv/bin/python -m scripts.review21 "$run/pages" "$run/$split"
done
.venv/bin/python -m scripts.report21 "$run/pages" "$run/dev" "$run/final" "$run/report.json"
printf '%s\n' "$run"
```

See [validation log](../../PROGRESS.md) for outcomes. The full per-page records remain under each split's results.json. The compact report includes pair indices, failures, proxy hits, groups, costs and the pixel audit. Keep raw outputs local.
