# Phase 6A • External technical evaluation and study preparation

**Decision on 22 December 2026 UTC. Retain the benchmark. Hold product development and human enrollment.** The quality-aware verifier issued no explicit mismatch on 26 provisionally erroneous complete predictions. All eight symbol discrepancies occurred on predictions judged faithful by the same agent. No handoff to automatic approval or demonstrated labor savings. This is evidence against relying on this configuration. It does not settle whether a different system could help.

[Protocol](phase6a-protocol.md) · [Manifest and credits](phase6-independent-dataset-manifest.json) · [Agent judgments](phase6-judgments.json) · [Measurements and case records](phase6a-results.json) · [Claims](research-claim-evidence-matrix.md) · [Related work](phase6-literature-review.md) · [Competitors](competitor-evidence-matrix.md) · [Product assessment](phase6-product-assessment.md)

## Preservation and chronology

Started with main at 4e6b113, 126 tracked files and 20 additional Phase 5 files. The previous 44-file ZIP predates Phase 5. Verified all 146 paths against a new 426,800-byte local outputs/phase6a/base.zip, including seven modified tracked files. SHA-256 a1d0926feff59797a4d258ff6e2b830036cdae1fb9369d7bf9e2fa15b0148066. Inventory and base.sha256 reside alongside it. Neither archive contains Git history, private PDFs, model weights, credentials, environments or participant records.

Reproduced 123 tests and 12 focused transforms, all six freezes, historical 346-job replay using region-1.1, 463 demonstration and 435 study files and 45 manifest validations. The [prior audit](phase4-result-audit.md) separates the original and corrected results. Nine demonstrations still have 64 slots, two maps, seven partial drafts. Replayed all 13 browser states. Histories remain simulations.

[System identity](phase6-system.sha256) pins 67 files including application, scripts, lockfiles, policy and model manifest. Model files verified against [eight recorded digests](recognition-model-manifest.json), revision 1cef9f0bdcd6a4c63df7de1311fb0894593340cc, MIT declaration. CPU greedy generation, two threads, limit 128. Detector combined-v2 config 2.1, adaptive-v1 at 144 dpi. Parser, grammar, normalization and converter v1. Region-1.1 and policy E unchanged. Baseline and assisted review-1.0, native-1, English partial drafts only. No production changes. Original application hashes and benchmark manifest were pinned before opening results. The evaluation scripts were developed around the frozen application, including scoring after inference. No claim of external preregistration.

## Corpus and independence

Nine MIT OCW documents and three JOSS articles. Thirteen one-page PDFs including a second calculus page. Calculus, analysis, matrix vectors, algebra, probability, asymptotic recurrences, differential equations, mechanics and research software. Two JOSS pages have no marked expressions. Twelve documents meet the count target but only two publishing sources and heavily correlated OCW layouts limit transfer. Treat courses as distinct sampling families, cluster both pages of one document, and report JOSS separately. Previously unseen by this project does not exclude model training overlap.

OCW terms CC BY-NC-SA 4.0 subject to exceptions, JOSS article notices CC BY 4.0. See the [rights notes](phase6-literature-review.md). Keep original documents and adapted pages private. A thirteenth candidate JMLR download gave Poppler cross-reference errors and was excluded before the freeze. The model and benchmark code carry separate terms. No FormulaNet or OmniDocBench pages imported. No source TeX supplied with the evaluated PDFs.

Agent marked 177 spans from page images before inference, then checked a contact sheet and refined boxes. Annotations include 155 inline, 22 display, 50 complex, four figure labels, two fragments of a split expression and a numbered system equation. Two uncertain split fragments and ambiguous notation remain explicit. Poppler rasterized pages at 144 dpi. Trimmed to ink below gray 190. Coordinate convention top-left pixels. PDFium rendered inference images. Local reference strings and original authoring notes are under outputs/phase6a, pinned by hash. One agent performed both reference and outcome assessment. No independent human documents audit, second annotation, inter-rater agreement or blind arbitration. Discovery of a plus instead of minus in A11 and floor instead of ceiling in A74 illustrates reference error. Original strings remain frozen, both cases unknown for correctness. Literal and tree measures still use those strings. Potential additional mistakes include typography, token boundaries and punctuation. Never use these pages as a fresh test of changes informed by them.

## Detection and crops

One-to-one maximum-cardinality matching followed by total IoU. Twelve documents, 13 pages and 161 predictions. Counts below use rasterized detection bounds before crop padding. A miss means no qualifying match. It may be a partial detection or segmentation disagreement.

|IoU|True positives|Precision|Recall|F1|Inline hits|Display hits|Complex hits|Convertible reference hits|
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|.50|38|38/161 (23.6%)|38/177 (21.5%)|22.5%|30/155|8/22|16/50|26/109|
|.75|26|26/161 (16.1%)|26/177 (14.7%)|15.4%|21/155|5/22|10/50|17/109|

At .50 there were 139 misses, 123 unmatched predictions (9.46 per page) and zero extra detections overlapping a matched reference at the same threshold. Only 20/38 agreed on type. Requiring correct type leaves 15/47 predicted inline and 5/114 predicted display true positives. Reference-defined scope permits recall, not a unique precision denominator for unlabeled false positives. The other 68 spans contributed 12 matches at .50 and nine at .75. Two negative pages produced four detections. No page-level localization failures. No matches for nine linear algebra labels. Statistics matched three of 37.

Only 21/38 automatic crops enclosed the full ink box, including 6/16 complex cases. Eight had detector interference, one overlapped another reference region. Visual follow-up on automatic-inspection.png found seven clearly missing components and two more clipped denominators. 29/38 appeared to retain components. Neighboring punctuation or units visible in five, including a hyphen and kg. This visual proxy is unblinded. Eight of nine erroneous B predictions came from incomplete boxes. Exact coverage and visible retention differ because of glyph edges and box conventions.

## OCR and representation

|Measure|A • manual region plus border|B • .50 matched automatic|
|---|---:|---:|
|Submitted / 177|177|38|
|Complete output|175/177|38/38|
|Raw exact / complete|17/175|0/38|
|Canonical tree equal / complete|77/175|18/38|
|Full parse and validated MathML|83/175|20/38|
|Malformed / unsupported commands / unsupported structure|31 / 60 / 1|5 / 12 / 1|
|Faithful including formatting / error / uncertain among complete|149 / 17 / 9|28 / 9 / 1|
|Faithful among judged complete|149/166|28/37|
|Faithful per reference opportunity|149/177|28/177|
|Median OCR wall time|64.81 ms|66.77 ms|
|Median verification wall time|140.97 ms|141.45 ms|

All 161 detector crops returned OCR including 123 unmatched with no paired truth. A59 and A60 hit the generation limit and are counted as incomplete, excluded from the complete verification comparison. No model execution failure. Peak worker RSS 537,919,488 bytes across shared model lifetime. CPU timing is machine-specific. No replacement of missing crops. Canonical equality requires two parseable trees. It is conservative and includes no algebraic simplification. Formatting judgments tolerate harmless braces, font choice, operator spelling or incidental punctuation when scope is clear. 48 A and six B cases were explicitly coded format. Some pairs still have harmless raw spacing differences. Uncertain cases receive no correctness credit. Agent judgments are exploratory.

Supported reference subset conversion was 82/109 A and 20/26 B. Other complete inputs converted 1/66 and 0/12. All successful conversions validated structurally. A89, B6 and B42 passed conversion despite a transcription error. Leading A first error tokens include caret 11, xrightarrow 11, partial 10, comma eight and period eight. B partial five, comma two and bar two. Prioritize complete source regions, then derivatives, labeled arrows and accents. A caret without a base is a recognition failure or ambiguity, not permission to accept invalid input.

## Verifier results

A through E below identify policies, separate from region arms. Fractions use complete predictions. For each arm risk counts errors among judged passes, coverage includes unknowns, workload is all nonpasses. Precision excludes unknown truth. An empty denominator is undefined. [Full JSON](phase6a-results.json) includes supported, unsupported, complex, incomplete, source-quality and judgment subsets. No new mutations. Historical 67/68 explicit synthetic detections remain restricted to that experiment.

|Region and policy|Explicit recall|Mismatch precision|Intercepted|False mismatch|Wrong passed|Risk|Coverage|Faithful passed|Workload|
|---|---|---|---|---|---|---|---|---|---|
|A syntax|0/17|—|16/17|0/149|1/17|1/81|83/175|80/149|92/175|
|A inventory|0/17|0/7|17/17|7/149|0/17|0/71|73/175|71/149|102/175|
|A ordered|0/17|—|17/17|0/149|0/17|0/19|20/175|19/149|155/175|
|A spatial|0/17|0/7|17/17|7/149|0/17|0/19|20/175|19/149|155/175|
|A quality E|0/17|—|17/17|0/149|0/17|0/7|7/175|7/149|168/175|
|B syntax|0/9|—|7/9|0/28|2/9|2/20|20/38|18/28|18/38|
|B inventory|0/9|0/1|7/9|1/28|2/9|2/19|19/38|17/28|19/38|
|B ordered|0/9|—|9/9|0/28|0/9|0/3|3/38|3/28|35/38|
|B spatial|0/9|0/1|9/9|1/28|0/9|0/3|3/38|3/28|35/38|
|B quality E|0/9|—|9/9|0/28|0/9|—|0/38|0/28|38/38|

E marked 108/175 reference outputs unsupported and 60 review, with seven passes. B had 18/38 unsupported and 20 review. Across all 161 detections, 109 unsupported and 52 review. No passes. Scope check alone was unsupported on 142/175 and 34/38 respectively. Source quality was inconclusive on 55/175 and 14/38. H4 comparison against inventory misses the coverage tolerance and shows no recall gain.

### Error and finding audit

The following IDs refer to the individual JSON rows and preserved reports. This taxonomy is an engineering assessment following the run.

1. Missing components B42 (left side), B77 (right tail), B83 (argument), B128–130 (limit bounds), B150 (numerator). All seven boundary warnings gave a reason to inspect. None pinpointed the missing component. B6 flattened a square in a clipped fraction. Its contamination warning was nonspecific. B28 included the adjacent hyphen, a plausible use for the boundary cue.
2. Unsupported scripts A17, A29, A31, A34, A36–38, A40, A123, A143 and A173. The caret diagnostic identifies malformed structure without locating the correct PDF glyph. A8 and A176 added dots. A147, A165 and A168 introduced extra script or accent material. First-token syntax problems vary in relevance and can point at valid underlying notation. A89 substituted letter l for digit 1 in a diagram. A partial-object warning cannot diagnose this.
3. Two truncated partial derivatives A59–60 require recovery, no complete recognition. A human still needs the original. The complexity of valid commands is a separate issue from truncation.

No localized mismatch finding on any of 26 complete errors. The 17 A structural or symbol errors and eight B structural or incomplete errors were provisionally treated as potentially consequential. B28 is an extra boundary mark. No independent severity assessment. Inventory warnings on A4, A6, A22, A24, A28, A121, A132 and B110 could mislead on otherwise faithful predictions. Seven of 149 and one of 28 respectively. All suppressed at final routing. The two arms share sources. Do not treat these as independent replicates.

## Output and accessibility

Thirteen page extracts produced thirteen explicitly partial simulation drafts with warnings and 161 region links. No mapped full document, simulated completed review or genuine human export. Only 20 matched slots converted, leaving 157 reference opportunities without a paired MathML representation. 52 total math nodes include 32 unpaired candidates, including two on negative pages. That is not a count of invented equations because some unmatched boxes are fragments. Zero redundant matches at .50 does not exclude duplicate content across prose and appendix. No verified in-place insertion. No original semantic heading hierarchy was reconstructed. Numbered equation 1 on 6-1 and figure labels on 5-1 require inspection. No marked tables. One diagram unresolved. All drafts disclose general gaps. A generic warning cannot enumerate undetected regions.

[Prose diagnostic](phase6-controls.json) counts 25/1,583 unmatched ASCII word occurrences of length at least four against Poppler layout text, and one inversion among 824 consecutive shared unique anchors. These proxies include extraction artifacts. Full prose omissions, order, duplicates and placement require independent page review. [Screen-reader protocol](phase6-screen-reader-protocol.md) records measured contrast, browser checks and pending interactions.

## Recovery and reproduction

From the repository root, the historical prerequisites are in [Phase 5](phase5.md). Keep outputs private. Use fresh directories. A standalone restore can unpack the source-only handoff ZIP into a new temporary folder. Use an approved local copy of `outputs/phase6a/{originals,pages,refs.json}` for the scored replay. The source PDFs are not included in the archive. One-page derivatives used pdfseparate with the selected page number. Poppler changes its trailer ID on repeat. Use the cached derivative or replace only the newly generated trailer bytes after the last trailer marker with the manifest's recorded trailer before checking the exact PDF digest. Never edit an original. The private transcription file cannot be reconstructed from its digest. Preserve the private labels, inspection notes and raw timing separately under local restrictions.

```sh
uv sync --locked --no-editable --reinstall-package docproof --python 3.12
uv pip check
p=.venv/bin/python
$p -m pytest -q
$p -m pytest -q -k test_transform
.venv/bin/ruff check .
.venv/bin/ruff format --check .
.venv/bin/mypy src tests scripts
git diff --check
shasum -a 256 -c docs/research/phase6-system.sha256
for f in docs/research/*-freeze.sha256; do shasum -a 256 -c "$f"; done
```

In a new restore only, create the optional OCR environment and fetch pinned public artifacts if absent.

```sh
uv venv outputs/recognition/clean --python 3.12
uv pip sync --python outputs/recognition/clean/bin/python --only-binary :all: --require-hashes scripts/recognition-requirements.txt
$p -m scripts.setup_recognizer
```

Run the following with the original local prerequisites in place. The scorer regenerates quantitative sections. Agent-coded visual observations and handoff metadata in the results file are additional.

```sh
r=$(mktemp -d outputs/replay6.XXXXXXXX)
$p -m scripts.external_eval "$r/run"
$p -m scripts.external_score "$r/run" docs/research/phase6-judgments.json "$r/score.json"
$p -m scripts.page_audit "$r/run" "$r/score.json" "$r/control"
$p -m scripts.pilot "$r/orders.json"
cmp "$r/orders.json" docs/research/phase6-assignments.json
$p -m scripts.access_probe "$r/navigation"
```

Optional browser commands require the [Phase 5](phase5.md) pinned NODE_PATH directory, Chrome, existing simulated release, original replica and navigation directories.

```sh
node scripts/contrast.cjs "$r/contrast.cjs"
NODE_PATH="$PWD/outputs/phase5/tools/node_modules" node "$r/contrast.cjs" outputs/phase5/release "$r/browser"
NODE_PATH="$PWD/outputs/phase5/tools/node_modules" node scripts/draft_checks.cjs "$r/browser.json"
```

### Actual checks and discrepancies

On resumption several Mac files were offloaded. Initial in-place import and cache reads timed out. Restored the verified archive into temporary storage, reinstalled locked dependencies and verified the model through the pinned downloader. Two completed clean-workspace runs produced 2,934 files each with equal nonmeasurement artifacts and all 338 token sequences identical. Measured timings and peak memory vary. Local completed outputs under outputs/phase6a/replica. The first incomplete attempt remains in run.log. An early inspection ran before A161 was available and was repeated. Poppler reported a font cache warning, images were inspected. The first restore's Ruff run included the OCR environment activation script outside Git. The separate source-only restore passed 129 tests, 12 coordinate tests, locked dependency checks, Ruff lint and format, strict mypy on 67 files and all six prior freezes. Initial Git mmap timeout cleared on retry. Preserved earlier versions of five documentation files under pre-update and updated from their verified archive bytes. Offloaded local caches may require another clean restore. No claim that the entire historical Git object database is recoverable.

The original uncommitted Phase 5 files remain uncommitted. Review the [new inventory](phase6a-freeze.sha256) before any checkpoint. After authorization, separately checkpoint Phase 5 and Phase 6A source and rights-cleared records. Arrange an approved encrypted offline copy on another device and test restoration. Exclude credentials, private docs, blueprint, participant material, restricted sources, generated images and weights. Preserve private irreplaceable annotations and acquisition records separately if permitted. A same-disk archive cannot survive device loss. No external transfer of project documents, commit, push, purchase or payment. USD 0.

## Readiness decisions

|Gate|Disposition|
|---|---|
|Technical benchmark|Ready for same-host replication, insufficient for a population estimate|
|Independent ground truth|Blocked pending dual annotation, ambiguity and page-level arbitration|
|Verification usefulness|No demonstrated positive natural mismatch signal|
|Document reliability|Partial drafts only|
|Access testing|Fixtures ready. Screen-reader and specialist outcomes pending|
|Human study|Design and simulated checks ready. Hold execution and reconsider cue quality|
|Faculty discussion|Ready with two-page local proposal|
|Institutional approval|Draft materials only. No determination or approval|
|Commercial validation|Hold. No user benefit or willingness-to-pay evidence|
|Scientific publication|Hold efficacy and originality claims. Independent replication and rights review first|

[Human protocol](phase6-human-study-protocol.md) · [Analysis](phase6-statistical-analysis-plan.md) · [Ethics drafts](ethics/README.md) · [Learning guide](../learning/scientific-evaluation.md). Only the owner can authorize Phase 6B and external contact. Seek a faculty PI, independent references, approved forms and written institutional clearance before participant activity. First consider whether an experiment with such sparse relevant cues is worth participants' time. No Phase 6B activity started.
