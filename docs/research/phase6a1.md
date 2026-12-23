# Phase 6A.1 · Technical feasibility decision

**NO-GO. Stop the tested visual verification approach.** On the fixed evaluation sources the combined prototype flagged 3 of 8 provisionally critical natural errors. A leading-script check alone found exactly the same three. Visual alignment warned on none and accepted the only error it could render. The combined rule deferred on that case because the diagram supplied no native glyphs. There is no demonstrated incremental warning benefit to justify the rendering step.

This decision applies to the tested pipeline. Only one scored natural error survived conversion, so these results cannot rule out all forms of source-grounded verification. No production behavior changed. No Phase 6B, enrollment, commercial work or publication is authorized by this report.

## Engineering targets

|Target|Fixed evaluation result|Decision|
|---|---|---|
|Explicit recall at least 50%|3/8, 37.5%, document bootstrap 14.3–80.0%|Below target|
|Warning precision at least 80%|3/3, only three warnings|Point estimate passes, reliability unresolved|
|Substantially fewer false warnings than E|0/92 for both|Impossible to demonstrate reduction from zero|
|Useful nonzero acceptance|8/100 accepted, zero observed errors among eight, 89/100 deferred|Coverage observed, usefulness and safety unknown|
|Improvement over simple checks|No additional true warnings over orphan syntax. Inventory alone accepted 39/100 with zero observed errors.|No demonstrated advantage|

The result most likely to mislead is pooled recall of 11/17. Eight detections came from nine development errors. The other three came from eight evaluation errors. All eleven were detected without comparing images. No suggestion of tuning or continuing to a new phase follows from these figures.

## Read the evidence

* [Locked exploratory protocol](phase6a1-protocol.md) and [machine-readable results](phase6a1-results.json)
* [Case-level taxonomy](phase6a1-failure-taxonomy.md) traces 139 missed regions, 161 automatic verification routes and eight inventory discrepancies.
* [Detector comparison](detection-baseline-comparison.md) gives precision, recall, F1, overlap, containment and runtime. The frozen method found 38/177 against 35 and 4 for two earlier local methods. Only 21 matched crops enclosed the full reference.
* [Source-grounded verification](source-grounded-verification.md) separates recognition, conversion, error detection and controlled probes. It reports exact denominators, category results, costs and limitations.
* [Prior work and novelty](research-novelty-assessment.md) and [learning notes](../learning/visual-mathematical-verification.md)

## Independence and scope

The [original investigation](phase6a.md) used nine MIT OpenCourseWare documents and three JOSS articles, 13 pages, two negative pages, 155 inline and 22 displayed annotations. [Manifest](phase6-independent-dataset-manifest.json) records URLs, rights, local derivative hashes, geometry and a private reference digest. Earlier predictions, labels and aggregate patterns had already been inspected. The new split was fixed before new scores and no threshold was tuned. IDs 1, 2, 3 and 10 form development. IDs 4 through 9, 11 and 12 form the retrospective holdout. All pages of a document remain together. Reported intervals describe resampling this small collection. They do not repair prior exposure, common curricula or agent labeling error.

No published benchmark with verified matching native pages, usable rights and trusted transcriptions was established. The closest available experiment uses premarked A regions and existing agent judgments. It isolates recognition from automatic localization, but does not meet the stronger standard of independent reference truth. There is no externally comparable learned-detector result. These limitations prevent a positive feasibility claim.

## Environment and replay

Local macOS 27.3.1 arm64, Python 3.12.7, DocProof 0.3.0, pypdfium2 5.15.2 with PDFium 159.0.8149.0, Pillow 13.0.0, Node 22.17.1, Playwright Core 1.66.1 and Chrome 159.0.8154.113. Existing [model manifest](recognition-model-manifest.json) pins breezedeus/pix2text-mfr-1.5 at 1cef9f0bdcd6a4c63df7de1311fb0894593340cc, MIT declaration, ONNX Runtime 1.32.0 CPU, greedy generation with two threads and limit 128. Reused the frozen recognition run. No training, new models, paid calls or additional packages.

Run in a fresh local copy of the repository with these uncommitted scripts and the approved private Phase 6A tree at `outputs/phase6a`. This run used a restored source-only workspace due to offloaded desktop files. The prior handoff archive alone does not include the new scripts. Required subpaths are originals, pages, refs.json and replica. See [recovery instructions](phase6a.md#recovery-and-reproduction) for pinned data and replay. Use a new workspace for a repeat so exclusive output creation preserves earlier runs. The adjacent tools directory below is the existing Phase 5 browser environment.

```sh
uv sync --locked --no-editable --reinstall-package docproof --python 3.12
uv pip check
p=.venv/bin/python
$p -m pytest -q
$p -m pytest -q -k test_transform
.venv/bin/ruff check .
.venv/bin/ruff format --check .
.venv/bin/mypy src tests scripts
for f in docs/research/phase*-freeze.sha256 docs/research/phase6-system.sha256
do
  shasum -a 256 -c "$f" || exit 1
done
mkdir -p outputs/phase6a1
$p -m scripts.pivot_detect
$p -m scripts.pivot_prepare
NODE_PATH=../tools/node_modules /usr/bin/time -l node scripts/pivot_render.cjs 2>outputs/phase6a1/browser.log
$p -m scripts.pivot_visual
$p -m scripts.pivot_score
```

The local results.json was copied to phase6a1-results.json. Compare decisions, counts and intervals before timings. Font substitution or browser changes can change raster distances. `cases` joins A IDs to opaque prediction and report hashes, conversion, labels, evidence and actions. A means provisional acceptance, W explicit warning and R referral. `parse` is the historical parse field and `syntax` the report check. `probes` is separate. `scores` uses test for the fixed evaluation split. Counts are num and den, null is undefined. The detector and uncertainty fields are explained in the linked reports. Private screenshots, predictions and references remain outside the deliverables.

Checks passed in the restored workspace. All 129 prior tests and two added guards passed, with 12 transform tests also rerun separately. Dependency compatibility, Ruff, format, mypy and all seven phase freeze lists plus system identity passed. The first audit assumed every baseline crop carried adaptive metadata. Fixed by reversing known padding and retaining six unusable proposals. The earlier score file was retained privately before adding coordinate residuals and detector bootstrap intervals. No experiment was selected for favorable results.

**Decision remains NO-GO. Stop here.**
