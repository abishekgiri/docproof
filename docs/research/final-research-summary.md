# DocProof • Final research summary

**Closed after Phase 6A.1. NO-GO approved by the project owner.** Stop the current visual mathematical verification approach. The evidence does not justify a reader trial, deployment or another development phase. No participants were recruited and no human accessibility benefit was measured.

**Main result.** On 100 evaluable natural OCR predictions from the fixed evaluation sources, the combined verifier flagged three of eight provisionally critical errors. A simple rule looking for a leading superscript or subscript marker flagged exactly the same three. Rendering added no true warnings. The only incorrect prediction that converted to MathML passed the visual comparison.

[Research record](#research-record) · [Why verification failed](#why-verification-failed) · [Reusable work](#reusable-work) · [Portfolio summary](#academic-portfolio-summary) · [Discussion questions](#questions-for-university-accessibility-specialists) · [Recovery](#preservation-and-recovery)

## Original hypothesis

A blind or low-vision reader might hear a fluent rendition of the wrong equation. An OCR engine can turn a minus into multiplication or move a term outside a radical while leaving an expression that parses cleanly. The initial question was whether a reviewer could detect more consequential transcription errors for a given amount of work by tracing each prediction to the source PDF.

The testable technical prerequisite was that independent checks on source characters, layout and visible ink could identify discrepancies more usefully than simple rules, with explicit uncertainty when evidence was inadequate. The later visual experiment asked whether rendering the prediction could add information without requiring a correct reference transcription at inference time. The broader question about human effort remained untested. See the [initial assessment](assessment.md) and [verification scope](verification-scope.md).

## Research record

The following cohorts have different units, labels and purposes. Never combine their percentages into one accuracy measure.

|Stage|Implementation and evidence|Interpretation|
|---|---|---|
|1A and 1B|Bounded local PDF processing, page renders, coordinate transforms, text and glyph evidence, reading-order analysis. The [layout evaluation](phase1b.md) recovered 78/91 reference block pairs in order by first record.|Page coordinates and native indices support tracing errors. Generated characters without ink boxes and imperfect order limit reconstruction.|
|2A and 2A.1|Compared operator lines with typography, geometry and grouping. On the [authored final set](phase2a1.md), the refined detector matched 81/94 regions at intersection over union (IoU) .50. Adaptive crops were complete for 71/81 matches.|A detector can overlap an expression yet cut off a critical mark. The crop gate failed. The authored data are spent.|
|2B|Local, pinned Pix2Text recognition on reference and automatic crops. [Pilot](phase2b.md) agent review judged 22/24 reference-crop predictions and 18/22 available automatic predictions faithful. Two automatic regions were absent.|Reference crops helped isolate OCR errors. Even a careful crop preserved a minus-to-dot mistake. Small pilot judgments are provisional.|
|3|Restricted parser, representation tree and MathML conversion. [Conversion study](phase3.md) converted 24/24 references and 45/46 pilot predictions. All 69 converted outputs validated structurally.|Validation established representability. An incorrect symbol can survive every structural check.|
|4|Compared syntax, inventory, order, spatial relationships and quality-aware routing. The [frozen verifier](phase4.md) explicitly flagged 67/68 critical controlled mutations, but 0/8 labeled errors in the final natural OCR group.|Authored errors disproportionately exercised supported checks. A deferred error did not earn detection credit. The later adapter replay remains separate.|
|5|Built a [local review and export prototype](phase5.md) with evidence, proposals, separate confirmation and a release gate. All nine simulated packages were blocked from human-reviewed release.|Audit history and release controls worked in demonstrations. There were zero real reviewed documents.|
|6A|[External-page study](phase6a.md) used 13 pages from nine MIT OpenCourseWare documents and three JOSS articles. The detector matched 38/177 agent-marked regions. Only 21/38 resulting crops enclosed the marked region. The final verifier issued zero explicit discrepancies across 26 provisionally incorrect complete predictions in two overlapping arms.|Real page complexity exposed poor coverage. The two arms share sources and cannot be counted as independent replications.|
|6A.1|[Final investigation](phase6a1.md) compared three local detectors and seven verification policies. It isolated OCR by using the 177 premarked crops. No threshold was adjusted after scoring.|The visual method added no correct warnings over the orphan-script rule. The approved outcome is to stop.|

### What the audit established

The [localization audit](phase6a1-failure-taxonomy.md) attributed 93 misses to zero intersection, 44 to fragments, one to an oversized proposal and one to displacement. Projected detector edges agreed with device coordinates within half a pixel. Relaxing IoU from .50 to .25 recovered only 22 additional matches. The predicted display class disagreed with 18 of 38 matched annotation types. Type did not govern the original assignment. The evidence points to missing proposals and grouping problems, with additional local ambiguity about annotation boundaries.

The [same-input detector comparison](detection-baseline-comparison.md) found 4, 35 and 38 matches for operator lines, combined and combined-v2 respectively. The last method attained .236 precision, .215 recall and .225 F1 overall. It improved on operator lines but left most marked mathematics uncovered. These are local controls. Rights, native page correspondence and execution constraints prevented a comparable published benchmark run.

All 161 automatic crops returned OCR. Of these, 109 stopped at conversion, seven at source quality and 45 at boundary checks. There was no final acceptance or discrepancy. The 123 unmatched proposals had no paired transcription truth. The eight internal inventory findings on provisionally faithful predictions were consistent with five partial neighboring-glyph cases and three radicals represented structurally rather than as literal tokens. The final verifier suppressed all eight.

## Why verification failed

**The visual check rarely reached an error.** The 177 reference jobs yielded 175 complete predictions. Excluding nine ambiguous judgments left 166 scored cases, comprising 101 faithful, 48 faithful formatting alternatives, 16 structural errors and one symbol error. Of 81 scored predictions that converted, 80 were provisionally faithful. The remaining 16 errors never reached visual comparison. A grammar designed to reject unsupported input prevented the renderer from inspecting most errors.

**The successful warning signal was already available in raw text.** A leading caret or underscore can indicate a script with no base. That test alone found A123, A143 and A173. The combined detector produced the identical warning set. The 11/17 pooled result is misleading for transfer because eight detections came from nine development errors.

**Appearance did not resolve the critical distinction.** In diagram label A89, the provisional reading was subscript one and OCR produced lowercase ell. Normalized ink distance was .110, inside the visual acceptance band. No native glyphs were available to disambiguate the image. Combined routing deferred. In a separate controlled sign edit, changing plus to minus barely shifted distance, from .055 to .059. The identity check noticed a difference. Shape normalization can erase small but decisive details, while font, spacing and glyph-boundary differences can penalize faithful renderings.

### Fixed evaluation results

The split was frozen before the new comparison. Earlier outputs and patterns were already known. This is a retrospective holdout, not untouched independent validation. Of eight evaluation documents, seven contributed 100 scored predictions and four contributed the eight errors. All eight errors were inline. The other 92 predictions were provisionally faithful.

|Policy|Errors warned|True / all warnings|False warnings|Accepted|Errors accepted / accepted|Deferred|
|---|---:|---:|---:|---:|---:|---:|
|Always accept|0/8|Undefined|0/92|100|8/100|0|
|Always defer|0/8|Undefined|0/92|0|Undefined|100|
|Frozen quality-aware policy|0/8|Undefined|0/92|5|0/5|95|
|Symbol inventory|0/8|0/2|2/92|39|0/39|59|
|Leading script|3/8|3/3|0/92|0|Undefined|97|
|Visual only|0/8|Undefined|0/92|36|1/36|64|
|Combined|3/8|3/3|0/92|8|0/8|89|

Combined recall of 37.5% missed the proposed 50% target. A document bootstrap gave a 95% interval of 14.3–80.0% over 998 defined resamples. Three correct warnings cannot establish reliable 80% precision. The frozen policy already had zero false warnings. There was no room to improve that endpoint. Combined acceptance was 8%, all within the inventory control's accepted set. Zero observed errors in eight acceptances cannot establish safety. Deferring 89 cases provides no evidence of reduced workload.

See the [locked protocol](phase6a1-protocol.md), [method and uncertainty analysis](source-grounded-verification.md) and [case-level results](phase6a1-results.json). In these experiments acceptance is a simulated policy outcome. Only humans can confirm a transcription.

### Limits of the conclusion

* The annotations were agent-generated. The reference file is pinned, but its digest cannot adjudicate disputed notation, boundaries or severity. The experiment had no independent specialist truth.
* The sample was concentrated in two publication sources. Training exposure of the OCR model is unknown. Complex, displayed and image-based error coverage was sparse. There was only one renderable scored error.
* PDF glyphs and ink can share source defects. Greedy token pairing, Unicode normalization, partial membership and browser layout cannot establish grouping or mathematical intent.
* [Prior work](research-novelty-assessment.md) already includes rendered matching, comparison with input screenshots and selective prediction. This project establishes neither priority nor superiority over external systems.
* No reader study, screen-reader task evaluation, correction-time comparison or accessibility conformance assessment established a benefit. The negative decision concerns this implementation and evidence. Other approaches remain untested.

## Reusable work

|Component|Possible use|Boundary to preserve|
|---|---|---|
|[PDF ingestion and rendering](../../src/docproof/rendering.py), [text adapter](../../src/docproof/text_adapter.py)|Trace a quotation, figure label or suspected OCR error to its original page.|Keep resource limits, isolated serial parsing, native and text indices, coordinate tests and raw Unicode. Scanned pages may lack glyph evidence.|
|[Source regions](../../src/docproof/source_region.py) and crop records|Build a local annotation or document-quality audit workflow with page coordinates, crop hashes and warnings.|Preserve the original and the extent of each derivative. A crop is not proof of completeness.|
|[Restricted math grammar](supported-math-grammar.md) and conversion fixtures|Provide inspectable MathML examples for supported notation or regression tests for converters.|Reject unsupported constructs explicitly. Keep the original OCR and distinguish structure from fidelity.|
|[Review records](../../src/docproof/review_store.py) and [export scope](document-export-scope.md)|Prototype a traceable correction history and identify unreviewed sections in accessible-document work.|Keep proposals, decisions and human identity separate. Simulated events must never authorize release.|
|[Assignment](../../scripts/assignment.py), [scoring](../../scripts/pivot_score.py), protocols and frozen manifests|Compare detectors fairly, study selective prediction or teach evaluation with negative examples.|Separate authored mutations from natural errors, preserve source clusters and report undefined risk. Previously viewed splits are historical evidence only.|
|[Accessibility matrix](accessibility-test-matrix.md) and [screen-reader protocol](phase6-screen-reader-protocol.md)|Structure conversations about reading, navigation, correction and user burden.|Planning artifacts only. They provide no usability results or authorization to conduct a study.|

## Academic portfolio summary

**DocProof — Evaluating source evidence for mathematical OCR in PDFs**

Built a local Python research toolkit to trace mathematical OCR predictions to PDF regions, convert supported notation to MathML and evaluate transcription warnings. Compared detection and verification methods on authored fixtures and external documents with provisional annotations. On 13 external pages the frozen detector matched 38 of 177 marked regions. In a separate retrospective evaluation of 100 predictions, a combined verifier flagged three of eight potentially consequential errors, all also caught by a simple syntax rule. Documented the negative result, reproducible benchmarks and limitations of using visual similarity as evidence of mathematical fidelity. The project concluded without a human accessibility study.

## Questions for university accessibility specialists

These are discussion prompts only. No outreach or recruitment took place.

1. When preparing a course packet, which missing or mistranscribed symbols most often require escalation to a subject expert?
2. How do specialists establish that every inline formula, diagram label and continuation has been accounted for before release?
3. In which tasks do readers need to navigate a denominator, an exponent or a matrix cell independently? Which combinations of speech, braille, magnification and keyboard navigation matter most?
4. What evidence would let a blind reviewer investigate a suspected error without depending on a visual crop or a sighted intermediary?
5. How should an unresolved symbol be communicated so the reader can distinguish the author's notation, the OCR prediction and a proposed correction?
6. When source text, visible ink and instructor-provided markup disagree, who can resolve the discrepancy and how should the decision be recorded?
7. What is the cost of a false warning compared with a missed sign, and how should both be counted alongside review time and fatigue?
8. Which existing course-material formats, assistive technologies and institutional quality checks constrain a usable handoff?
9. What permissions, retention rules and privacy protections govern course PDFs, correction histories and examples used for teaching or research?
10. What evidence would justify rejecting a tool even if its average transcription score improved?

## Preservation and recovery

### What was checked

* The original 44-entry `outputs/phase4/recovery.zip` passed SHA-256 and ZIP integrity checks. Its member names matched `recovery-files.txt`. Its SHA-256 is `f1dd1433c1005f9fc52a767fad2cf7ca35149cef4909670753619cfeec3b7c7b`.
* Both `outputs/phase6a/base.zip` (146 files) and `outputs/phase6a/handoff.zip` (175 files) matched their historical checksums. Each member matched its inventory digest. The faculty proposal matched the handoff checksum list. The handoff SHA-256 is `fd9a4e14f92c75aa508fa538e4c91b020e8b7fec2aefb7fc3abbcab97b13a814`. It predates the final experiment and contains only the earlier 129 tests.
* The working source was compared with that handoff. The four updated top-level project notes and previously uncommitted Phase 6A.1 files are retained. Git HEAD at closeout was `84277fe299347ba4e3b063c7446eb61f311389cf`. Checking out this commit alone cannot restore the final state.
* The eight pinned model files, local originals, all 13 page derivatives, private reference file and 215 scored A/B reports matched their pinned hashes. The local Phase 6A.1 results matched the research copy byte for byte. This checks artifact identity, not annotation correctness.
* In a clean local staging directory, the locked rebuild, dependency check, **131 tests**, Ruff lint and formatting, and mypy on 73 files passed. All seven historical phase freeze lists and the Phase 6 system identity list passed. The host used macOS arm64, Python 3.12.7, uv 0.11.1 and DocProof 0.3.0. This closeout did not rerun model inference or conduct new experiments.

### Archive scope

Use the separate local `outputs/closeout/docproof-closeout.zip` together with `files.sha256` and `SHA256SUMS`. The ZIP contains the working source, tests, stubs, lockfile, authored benchmark definitions, protocols, prior frozen evidence, scored result files and documentation including this report. Its digest is kept outside the ZIP to avoid a circular checksum. Preserve the checksum files with the archive and keep a trusted copy of the digest separately.

This is a source snapshot. It excludes Git history, environments, installer caches, private PDFs, crops, raw predictions in local output directories, simulated review state, browser captures, logs, the separately supplied blueprint and model weights. Existing local artifacts remain in place. The ZIP does not replace a restricted backup of the private materials. A complete historical Git database, every ignored file and an off-device disaster recovery copy were outside the checks. Never publish the private recovery materials.

### Restore to a fresh directory

Start in the folder containing the three closeout files. Use a trusted ZIP and compare the recorded outer digest before extracting. These commands leave the current project untouched. They assume macOS tools, Python 3.12 and uv with the locked dependencies available locally.

```sh
set -e
bundle="$PWD"
shasum -a 256 -c SHA256SUMS
unzip -tq docproof-closeout.zip
restore=$(mktemp -d "${TMPDIR:-/tmp}/docproof-restore.XXXXXXXX")
unzip -q docproof-closeout.zip -d "$restore"
cd "$restore"
shasum -a 256 -c "$bundle/files.sha256"
for f in docs/research/phase*-freeze.sha256 docs/research/phase6-system.sha256
do
  shasum -a 256 -c "$f"
done
uv sync --offline --locked --no-editable --reinstall-package docproof --python 3.12
uv pip check
.venv/bin/python -m pytest -q
.venv/bin/ruff check .
.venv/bin/ruff format --check .
.venv/bin/mypy src tests scripts
```

The closeout rebuild used the same sync command without the offline flag. If an offline restore lacks wheels, obtain the exact locked dependencies through an approved source before continuing. A digest mismatch means the copy differs. Preserve both versions and investigate before treating it as a reproduction. Do not update freeze lists to make a check pass.

### Reproduce the results

1. **Inspect the archived evidence first.** Read the phase reports and JSON together. The [Phase 6A.1 JSON](phase6a1-results.json) contains per-case decisions, detector matches, controls and clustered intervals. The fixed evaluation table corresponds to `scores.test`. A, W and R in case actions mean provisional accept, warning and referral. Null ratios have zero denominators.
2. **Replay authored benchmarks in fresh output directories.** Follow [layout](phase1b.md), [localization](phase2a.md), [crop robustness](phase2a1.md), [recognition](phase2b.md), [representation](phase3.md), [verification](phase4.md) and [simulated review](phase5.md) in order. The first two localization splits are spent. Preserve the original Phase 4 adapter and its later development replay separately. Never use a replay to revise labels or choose a threshold.
3. **Restore private dependencies only where permitted.** Retain `outputs/phase6a/{originals,pages,refs.json,replica}`, the model files identified by the [model manifest](recognition-model-manifest.json), and any authorized local review or browser fixtures required by those protocols. Preserve the [source manifest](phase6-independent-dataset-manifest.json), credits and usage restrictions. Each page derivative has its own hash. Recreating pages with different PDF trailer IDs can change it. The private transcriptions cannot be regenerated from a digest.
4. **Reproduce the external study** using the [Phase 6A recovery instructions](phase6a.md#recovery-and-reproduction). Keep the OCR environment separate. The historical model was breezedeus/pix2text-mfr-1.5 at revision `1cef9f0bdcd6a4c63df7de1311fb0894593340cc`. Use only previously verified artifacts. Do not substitute another model, infer missing labels or treat repeated predictions as independent.
5. **Replay the closed experiment** using [Phase 6A.1 commands and environment](phase6a1.md#environment-and-replay). A cached replica avoids rerunning recognition. Use a new output location in a fresh restore, the recorded Playwright Core and Chrome versions, and the validated MathML path. Do not execute raw TeX. Compare counts, case identities and decisions before timings. Fonts, browser layout and host load can change distances and runtimes. Without the restricted inputs, only source checks, applicable authored tests and analysis of stored results are reproducible.

## Final disposition

The approved endpoint is a documented negative finding and a preserved research toolkit. Phase 6B was not begun. There is no active recruitment, publication, deployment or further development plan.
