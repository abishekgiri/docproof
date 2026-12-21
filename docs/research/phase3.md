# Phase 3 handoff · mathematical notation and MathML

**Ready for review. Recommend a restricted Phase 4 study after approval.** Keep an explicit review path for unsupported syntax and conservative differences. Do not auto-accept transcriptions. The data show why the distinction matters. Both readings of A minus B parse and render even though one changes the operator.

[Protocol](phase3-protocol.md) · [Grammar](supported-math-grammar.md) · [Frozen fixtures](math-representation-manifest.json) · [Results](phase3-results.json) · [Hashes](phase3-freeze.sha256) · [Technology study](math-representation-literature.md) · [Tutorial](../learning/math-representation.md)

## Baseline and provenance

The starting tree was clean on main at 726388bb04c192a415e12e02cd9b31d666bae98a, already a recoverable checkpoint. Preserve this revision. After review and explicit approval, a separate local Phase 3 commit including the new untracked files would provide the next checkpoint. No commit, remote change or publication here.

Before changes, 94 tests passed including 12 transform cases. Historical checksum lists passed. Rebuilt the synthetic sources, localization assets and paired pilot including the manifest. Compared archived records with both existing recognition runs, including 46 matched token sequences. Checked a fresh real CPU smoke separately. No bulk OCR rerun. Original blueprint SHA-256 remained 117d7cc24825693d05ef37fdf76d718dcaaf1062f09f15a8d2a8f7f2b65fde0f.

Recounted the [archived reviews](phase2b-results.json). A had 22/24 faithful (91.67%) and 10/24 normalized exact (41.67%). B had 18/22 faithful (81.82%), 18/24 end to end (75%). These reflect the previous agent's visual judgments. The archived 45 warm requests had median 89.132 ms and the worker peaked at 520,667,136 bytes (496.5 MiB). Model payload 119,654,633 bytes. These historical values are distinct from new conversion measurements. No additional mandatory package, no model changes, $0 spent.

## What was measured

References are evaluation inputs only. A is recognition from a reference crop. B is recognition from an automatic crop. The replay reads the two missing B records without treating them as predictions. Measurements use the archived raw strings, one pass per submitted input.

|Population|Parsed/submitted|Rejected|Generated/submitted|Generated/parsed|Profile passes/generated|
|---|---:|---:|---:|---:|---:|
|Reference|24/24|0|24/24|24/24|24/24|
|A|24/24|0|24/24|24/24|24/24|
|B|21/22|1|21/22|21/21|21/21|
|Predictions|45/46 (97.83%)|1/46 (2.17%)|45/46|45/45|45/45|

All 69 generated outputs passed. Together, A and B had 35 identical structures, 10 differences and one unavailable comparison. The table reports comparison with each supplied reference. All references converted. Every same or different entry converted. Missing entries have no prediction.

|Case|A|B|
|---|---|---|
|lecture-2|same|same|
|register-1|different|different|
|glossary-11|same|missing|
|grid-4|same|same|
|probability-1|same|same|
|trig-1|different|different|
|lecture-5|same|same|
|chains-1|same|missing|
|errata-4|same|same|
|lab-1|same|same|
|lecture-6|same|same|
|rational-1|same|same|
|rational-2|same|same|
|quadrature-4|same|same|
|energy-3|same|same|
|chains-7|same|same|
|quadrature-7|same|different|
|trig-6|same|different|
|lab-4|different|unsupported|
|rational-3|same|same|
|quadrature-6|same|same|
|switching-2|different|different|
|matrix-3|same|same|
|switching-3|same|different|

## Actual error evidence

- register-1 A and B both read `A \cdot B`. Token sequence A, space, operator, space, B. The tree is a sequence of identifier A, operator · and identifier B. The reference node `operator@1-2` has value −. The candidate `operator@2-7` has value ·. Path `root/item[1]`. Actual A output follows.

```xml
<math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>A</mi><mo>·</mo><mi>B</mi></mrow></math>
```

- quadrature-7 B changed `j=0` to `1=0`. At `root/item[0]/subscript/item[0]` an identifier became a number. The upper limit 4 survived.
- lab-4 A kept a radical over an overline containing text for x + 1. The reference radical covers the mathematical sequence x + 1. The comparison records a sequence-to-overline change at `root/radicand`. B used `\boldmath` at offset 18 inside `\mathrm`. The lexer rejected the command. Its raw string and tokens remain available. No reference substitution.
- switching-3 B has only two aligned rows. `root/row[2]` is absent. The evidence retains AMBIGUOUS_BOUNDARY and incomplete crop, even after successful XML validation.
- rational-1 matches the nested fraction through spacing changes. Five differences occurred on previously faithful predictions. In trig-1 A/B and trig-6 B, the control word cos and an operatorname construction retain different kinds. In switching-2 A/B a bracketed matrix and bmatrix retain different wrapper nodes. None of the five comparable predictions previously judged incorrect agreed structurally. One other incorrect prediction was unsupported. These are development observations with a supplied answer, **not** verification accuracy.

## Controlled experiments

Expected labels were frozen before implementation, including nine existing mutations. Measured on 56 pairs. All 34 consequential pairs were comparable and differentiated (100%, target 95%). Zero false agreements observed. All 18 controls were comparable. 16 agreed (88.89%, target 90%). Two false disagreements, `\cos(t)` vs `\operatorname{cos}(t)` and bmatrix vs a matrix with explicit square fences. They mirror the five natural formatting discrepancies. Do not tune v1 or count these as transcription errors. The miss limits unattended use but leaves script, operator and row checks useful for research. Four separately malformed candidates (closing delimiter, script, fraction, row width) were NOT_COMPARABLE. Zero of 21 frozen unsafe inputs accepted, 20 unsupported commands and one malformed input. All 10 separately hand-authored ordered XML signatures matched. No unexplained loss in these inspected structures.

The same agent designed and evaluated these small, correlated fixtures. Each formatting case shifts the rate by 5.56 points. No independent holdout, confidence guarantee, human access test, commercial readiness or novelty claim. Preserve the labels and reserve new documents for later studies.

## Implementation and limitations

New modules in src/docproof are notation.py, mathml.py, math_evidence.py, math_convert.py and math_compare.py. See [architecture](../architecture/prototype.md), [decisions](../../DECISIONS.md) and the linked research files. New replay and tests are scripts/evaluate_math_representation.py and tests/test_math_representation.py. README, AGENTS, PLANS, ROADMAP and PROGRESS track this gate. Historical sources, predictions and locks remain unchanged.

The lexer advances by whole control word, whitespace run or individual symbol. The recursive-descent parser requires the entire stream. Ordered immutable nodes preserve identifiers, decimal numbers, operators, fraction numerator and denominator, radicand and index, scripts, fences, functions, accents, rows and cells. Each node has local kind/span ID and role. Infix items retain order. Canonical comparison separately normalizes documented aliases, spacing and limited grouping. Positional changes are explainable but can cascade. An early kind mismatch stops deeper alignment. For example swapping fraction arguments changes numerator and denominator separately. Changing `\sqrt{x+1}` to `\sqrt{x}+1` changes the root from sqrt to sequence. The utility cannot infer a unique edit or mathematical meaning.

The evaluator joins page and index, annotation and crop boxes, original and crop hashes, source and candidate IDs where available, model revision, recognition status and warnings. The 46 raw strings, reconstructed token strings, source objects, IDs, statuses, hashes, warnings and page/index relationships were cross-checked against the archive and manifest. Reference crops have no automatic candidate. CLI input can supply less context. Standalone conversion never invents missing provenance. References, review labels and exact-match metrics do not enter the prediction parser.

The XML plan maps sequences to mrow, identifier/number/operator/text to mi/mn/mo/mtext, fractions to mfrac, scripts to msub/msup/msubsup, display sum/product limits to munder/mover/munderover, radicals to msqrt/mroot (radicand first), overline to mover, tables to mtable/mtr/mtd and fences to mo. Rendering approximates spacing, font and alignment. Literal whitespace survives in XML but browser presentation can collapse it. Display selection is expression-wide. No general TeX spacing or script-style engine.

Profile v1 bounds characters and UTF-8 bytes before XML parsing, excludes declarations, processing instructions and extra namespace declarations, checks well-formedness, expanded MathML names, exact attributes (display and restricted normal mathvariant), allowed tags, text and tails, arity, ordered child locations, element count and depth against a regenerated layout plan. Unexpected links, events, foreign elements and annotation payloads fail. This internal round trip shares mapping logic. Independent signatures check selected examples only. No external XML interface or complete standards validation.

Use the [documented ceilings](supported-math-grammar.md). No TeX engine, expansion, dynamic evaluation or network in conversion. CLI file limits are 16 KiB for text and 256 KiB for recognition JSON with a metadata depth guard. Treat local files, interpreter and output directories as trusted infrastructure. No hardened OS isolation, wall-clock timeout, hard memory quota or transactional two-file publication. XML limits apply to published markup, not retained JSON. Existing outputs are protected. The evaluator assumes frozen trusted files and creates a new directory.

## Replay

Run from the repository root. These commands require the locked environment and tracked research evidence only. Model weights and TeX are unnecessary for the new experiment.

```sh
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
shasum -a 256 -c docs/research/phase2b-freeze.sha256
shasum -a 256 -c docs/research/phase3-freeze.sha256
mkdir -p outputs
work=$(mktemp -d outputs/math-review.XXXXXXXX)
.venv/bin/python -m scripts.evaluate_math_representation "$work/first"
cmp "$work/first/results.json" docs/research/phase3-results.json
.venv/bin/python -m scripts.evaluate_math_representation "$work/second"
diff -qr "$work/first" "$work/second"
.venv/bin/python -m docproof.math_convert --latex 'E=mc^2'
printf '%s' 'A-B' > "$work/ref.tex"
printf '%s' 'A \cdot B' > "$work/pred.tex"
.venv/bin/python -m docproof.math_convert --input "$work/pred.tex" --output "$work/pred.json" --mathml-output "$work/pred.mml"
.venv/bin/python -m docproof.math_compare --reference "$work/ref.tex" --candidate "$work/pred.tex" --output "$work/diff.json"
```

For an existing pilot run use `.venv/bin/python -m docproof.math_convert --recognition outputs/recognition/run1/quadrature-7-B.json --display`. Exit 0 means successful processing including a detected difference, 1 means unavailable comparison or failed conversion with evidence, 2 means usage or I/O failure. Preserve output files by choosing fresh destinations.

Inspect first/review.html locally, first/register-1-A.json for token and tree data, first/lab-4-B.json for rejection, first/switching-3-B.json for upstream warnings and results.json for differences. The 197 deterministic artifacts consist of 70 records, 69 XML files, 56 paired records, summary and static preview. Performance goes to stdout.

## Engineering results

All commands in the validation block passed. 106 tests (94 historical and 12 new), zero failures or skips. The focused transform run passed 12 with 94 deselected. Ruff, formatting, strict mypy across 48 sources, package consistency, diff checks and all four freezes passed. Repeated in a fresh temporary source copy with a new locked environment on this Mac. All 197 Phase 3 files were byte-identical, including the archived summary. This checks same-host reproducibility, with cached packages available. No cross-platform inference claim.

Existing inspect, render, extract and localize commands reproduced saved output, accounting for the prior extract version field. Recreated 527 Phase 2A assets and 942 Phase 2A.1 source and evaluation files, including fixed and adaptive crops. Metrics and audits agreed excluding volatile measurements. Pilot directory matched bytewise. The existing isolated optional recognizer on energy-3-A produced `\int _ { - 1 } ^ { 1 } u ( x ) ^ { 2 } \, d x`. Both this record and the stored quadrature-7-B CLI record converted. See the [earlier replay instructions](phase2b.md) for model prerequisites.

Headless Chrome 159 rendered the local static page. Visually inspected the first viewport including h greater than zero and the minus/dot pair. Browser reported macOS display-link, helper resource and allocator warnings but exited successfully and produced the screenshot. No screen reader, braille or independent human review.

|First run on macOS, CPython 3.12.7|Minimum|Median|Maximum|
|---|---:|---:|---:|
|Tokenize and parse with envelope, 70 attempts|10.375 μs|52.000 μs|132.750 μs|
|Generate and validate, 69 supported|22.500 μs|62.708 μs|110.833 μs|
|XML bytes, 69 outputs|96|237|543|

17,577 XML bytes total. Monotonic in-process timings exclude JSON writes, comparison and OCR. Peak process ru_maxrss including fixture replay was 23,019,520 bytes (21.95 MiB). Clean replay medians 51.708 and 56.709 μs, peak 21,774,336 bytes. Small samples, no performance guarantee.

## Phase 4 proposal only

**Question.** Can independent source evidence identify more critical transcription errors for the same human effort?

1. Link an immutable page raster and source crop, native character IDs and boxes, candidate coordinates and page transforms by document digest. Keep crop clipping, neighbor contamination and missing evidence explicit. Retain the original page region for checks beyond the crop.
2. Extract component hypotheses from the prediction tree. Align symbols to positioned characters, keeping unmapped and extra components. Compare relative baselines and scale for scripts, stacked geometry and a bar for fractions, limits around large operators, row counts and ink beyond crop edges. Compare minus, dot and bar shapes against local visual evidence. Check contradictory text layers and paths. Signals sharing a detector or font map can fail together.
3. Record supporting, conflicting and unavailable evidence by component with coordinates, rule versions and concise reasons. Route missing, unsupported, contaminated and disagreeing cases to review. Never reconstruct a missing row or consult a reference at decision time. Show the source alongside the disputed component. No confidence classifier in Phase 3.
4. Hypotheses for preregistration are that identity plus geometry improves critical-error recall over crop warnings alone at equal workload and that an independent raster check reduces operator misses on poor text layers. Compare warnings alone, native identity, geometry and combined evidence with an ablation for each channel.
5. Use this spent pilot for debugging. Reserve unseen document families with permitted sources and blinded double annotation, adjudicate criticality before scoring, and freeze rules first. Keep natural errors, localization misses and synthetic mutations in separate reports. Score only after decisions are sealed. Report coverage, review count and minutes per page, recall among critical errors, missed critical errors per all critical errors and residual critical errors per unflagged case. Include uncertainty intervals clustered by document.
6. Tentative research gate on supported data after feasibility sampling is to achieve at least 90% critical recall at no more than 30% reviewed, improving recall by at least 10 percentage points over warnings alone at equal workload. Report the mandatory-review floor and whole-pipeline results separately. Seek at least 30 natural critical errors across multiple families before interpreting point estimates. Sparse data or wide intervals mean inconclusive. Investigate every false acceptance. These targets cannot authorize automatic release.

**Decision.** Conditional go for a separately approved, narrow study. No-go for unattended verification. No Phase 4 code or new study started.
