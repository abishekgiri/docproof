# Phase 5 · Can evidence help a reviewer?

**Engineering prototype ready for review.** The clearest demonstration is register, region p1-c1. The PDF shows A minus B. The original recognizer returned `A \cdot B`. Native character 21 supports a minus. The reviewer sees the mismatch and an uncertain crop. In the scripted trial a proposal of `A-B` was saved and separately confirmed. The corrected machine assessment still requested review because completeness was inconclusive. Both records survive. This is a simulated interaction with a real OCR prediction. It provides no human performance estimate.

[Measurements and hashes](phase5-results.json) · [Prior hypotheses](phase5-protocol.md) · [Label and recovery audit](phase4-result-audit.md) · [All 106 natural cases](review-bottleneck-analysis.md) · [Literature](accessibility-and-review-literature.md) · [Export scope](document-export-scope.md) · [Accessibility matrix](accessibility-test-matrix.md) · [Study protocol](human-review-study-protocol.md)

## Run it now

From this working tree with the generated local artifacts, use a fresh copy to keep the experimental snapshots intact.

```sh
uv sync --locked --no-editable --reinstall-package docproof --python 3.12
p=.venv/bin/python
root=outputs/phase5/release
work=$(mktemp -d outputs/session.XXXXXXXX)
cp -R "$root/register" "$work/assisted"
cp -R "$root/register" "$work/baseline"
$p -m docproof.review validate --manifest "$work/assisted/manifest.json"
$p -m docproof.review serve --manifest "$work/assisted/manifest.json" --condition assisted
```

Open only the printed loopback URL in a private profile without extensions or sync. Select p1-c1, open the full page, compare the ink and hint. Enter a simulation alias, try `\input{x}` and validate. It should fail. Try `A-B`, validate, save the proposal and confirm the saved version. Read the history. Stop with Control+C in the terminal. Each launch prints a new secret URL. Compare the untouched baseline with the second command below. Seeing both is suitable only for demonstration.

```sh
$p -m docproof.review export --manifest "$work/assisted/manifest.json" --mode draft --output "$work/register.html"
$p -m docproof.review serve --manifest "$work/baseline/manifest.json" --condition baseline
```

To prepare a new simulated document and exercise the gate, use fresh paths. The final command intentionally returns 1. Bad arguments return 2. Success returns 0.

```sh
e=$root/algebra-evidence
$p -m docproof.review prepare --source "$e/algebra.pdf" --evidence "$e" --output "$work/new" --simulation
$p -m docproof.review validate --manifest "$work/new/manifest.json"
$p -m docproof.review export --manifest "$root/algebra/manifest.json" --mode simulation --output "$work/simulation.html"
$p -m docproof.review export --manifest "$root/algebra/manifest.json" --mode reviewed --output "$work/blocked.html"
```

## Observed scope

The nine source PDFs are locally authored, one page each. No outside document redistribution. Algebra and series are new controlled ReportLab examples. Each has a heading, inline math and four numbered displays. The other seven reuse [the authored corpus](../../scripts/corpus.py) and adaptive D detections. Register, lecture, rational, quadrature, switching, grid and bulletin have respectively 8, 10, 9, 10, 9, 8 and 0 candidates. These are development fixtures. The two-column bulletin is a negative example.

|Measure|Observed|
|---|---|
|Mapped / partial / unsupported pages|2 / 7 / 0|
|Candidate slots|64 including 10 manually supplied, 13 stored predictions and 41 without predictions|
|Simulated initial drafts|9, before any decisions|
|Later simulated events|Algebra one proposal and five confirmations. Series one unresolved. 59 candidates still awaiting confirmation overall|
|Human-reviewed attempts blocked|9/9 demonstration packages, including completed simulation|
|Independent participants, real reviewed documents|0, 0|
|Human speed, final accuracy, assistive technology usability|Unmeasured|

Under `outputs/phase5/release` inspect each directory's source.pdf, manifest.json, region PNGs, receipts, .math records, verification JSON, events.json, coverage.json and draft.html. Compare algebra/simulation.html to the draft, algebra/rejected.txt to saved events, and series/unresolved.html to the radical in the source. Coverage is a snapshot after scripted interactions. Use validate after further edits. The [scope note](document-export-scope.md) defines the release policy. A supplied reading map is a strong assumption. No general layout recovery, detection guarantee or verified nonvisual replacement for visual source inspection.

## Evidence and architecture

Before changes, reproduced 117 tests and five historical freezes. Replayed 60 authored source cases, 120 mutations, 120 controls, 60 real OCR outputs and 46 historical predictions. Both the original and corrected verifier runs reproduced their respective reports and overlays for 346 jobs, excluding machine measurements. No processing failures. On the original restricted synthetic slice 67/68 errors were explicit, 68/68 withheld and 68/68 correct controls passed. Natural passes were 2/24 manual, 0/22 automatic and 8/48 fresh final. Three automatic errors were critical. One additional case received no credit due to ambiguity. Ten uncertain fresh final cases were withheld. No independent labels. The post-study object safeguard remains a development result. No historical policy changes here.

Scope (54), syntax (46) and completeness (43) frequently overlapped. Of 23 mismatch-bearing natural cases, 22 ended in review. Showing the specific concern alongside the reason for uncertainty is the main intervention. The priority order is explicit mismatch, serious source or crop concerns including missing data and subordinate discrepancies, remaining unsupported inputs, then ordinary candidates. It estimates no probability. Filter by page, inline/display, progress, original decision or flags. Passing candidates remain selectable. Only unique applicable alignments support highlighted source positions.

Four modules in src/docproof implement the workflow. review_store.py binds source assets and replays decisions. review.py provides the command line and single-user HTTP server. review_ui.py separates shared editing from assistance. review_export.py generates self-contained snapshots. Each correction retains document and region, original and previous text, new string, regenerated MathML when valid, alias, note, time, condition, version, metrics and two links to prior records. A proposal is separate from confirmation. Unsaved changed text cannot be confirmed. Deferred and unresolved versions can preserve unsupported text. The machine recheck uses the existing evidence. No algebraic simplification, automatic repair or human approval by parsing.

Use only trusted local packages in a private directory. Server protections include loopback binding, unpredictable path, Host and Origin checks, form token, stale-head rejection, bounded POST and no arbitrary file endpoint. The source and manifest checks address accidental changes. They provide no authentication, rollback protection, complete hostile-file isolation or protection against a malicious local writer. Advisory locking requires POSIX. Budget limits include 60 items, 20 pages on validation, 48 MB of assets, 1 MB manifest, 500 events within 8 MB, 4096 characters per formula and 64 MB HTML. Replaying all records is costly. Do not expose the port, share URLs or redistribute outputs.

## Reproduction and checks

Use the locked Python 3.12 environment. For a checkout without generated data, use the authored corpus prerequisites in [Phase 4](phase4.md#replay) to build outputs/ink3, outputs/dev23, outputs/final23 and outputs/recognition/pilot. In a fresh tree only, prepare the expected paths with these commands.

```sh
p=.venv/bin/python
$p -m scripts.verification_cases outputs/phase4/inputs outputs/ink3 outputs/recognition/pilot
$p -m scripts.evaluate_verification decide outputs/phase4/inputs outputs/phase4/recheck
$p -m scripts.evaluate_verification score outputs/phase4/inputs outputs/phase4/recheck
```

With these prerequisites already present here, regenerate into unused directories. The optional npm installation is needed only for browser evaluation. Use installed Chrome or set CHROME to its executable.

```sh
p=.venv/bin/python
run=$(mktemp -d outputs/compare.XXXXXXXX)
$p -m scripts.review_demo "$run/release"
$p -m scripts.review_study "$run/study"
diff -qr outputs/phase5/release "$run/release"
diff -qr outputs/phase5/study "$run/study"
npm install --prefix "$run/tools" --no-fund --no-audit --ignore-scripts playwright-core@1.66.1 axe-core@4.14.1
NODE_PATH="$PWD/$run/tools/node_modules" node scripts/review_browser.cjs "$run/release" "$run/browser"
```

The full local replay included the install above, the following checks, historical inspect, render, extract, localization, recognition with the isolated cached model, conversion, verification, preparation, validation of 45 manifests, HTTP interaction and export. See local outputs/phase5/replay.log and validation.log. Existing commands and historical artifacts remain unchanged.

```sh
uv pip check
.venv/bin/python -m pytest -q
.venv/bin/python -m pytest -q -k test_transform
.venv/bin/ruff check .
.venv/bin/ruff format --check .
.venv/bin/mypy src tests scripts
git diff --check
for f in docs/research/*-freeze.sha256; do shasum -a 256 -c "$f"; done
```

123 tests passed, including all prior tests and six new tests in tests/test_review.py. 12 transform tests passed separately. No skips. Package compatibility, lint, formatting and strict types passed. The 197-file Phase 3 replay matched. A new environment with regenerated historical inputs reproduced all 463 release and 435 study files byte for byte. The final clean environment linked to the earlier scratch regeneration of Phase 4 inputs. This checks the same Mac and toolchain. Browser captures, timings and random session state are separate. Aggregate hashes in phase5-results.json use sorted relative paths, one line per file with lowercase SHA-256, two spaces, path and newline. Blueprint SHA-256 remained 117d7cc24825693d05ef37fdf76d718dcaaf1062f09f15a8d2a8f7f2b65fde0f.

No new mandatory dependencies. Existing PDFium, Pillow, ReportLab, OCR and fixture-tool licensing constraints continue. Browser tests used Playwright Core (Apache-2.0), axe-core (MPL-2.0) and locally installed Chrome under its own terms. No bundling of those tools. Total expenditure $0. No external backup or publication. See [recovery limits](phase4-result-audit.md).

## Decision

H4 has engineering support on simulated mapped examples only. H1–H3 and H5 remain open. Automated checks reported no violations on 13 states and seven incomplete contrast checks. Manual screen-reader testing and independent final correctness are pending. Study tooling covers 36 counterbalanced tasks, 24 natural and 12 synthetic. Read [accessible document generation](../learning/accessible-document-generation.md) and [human decisions](../learning/human-in-the-loop-systems.md) for terminal exercises.

**Go for independent research subject to approval. No-go for an MVP or deployment.** Proposed Phase 6 should freeze a new permitted document-family split, have independent specialists annotate full page coverage and transcriptions, sample real OCR failures and controls, measure selective risk versus coverage and compare baseline, assistance and existing accessible authoring tools at equal workload. Include specialist and blind-reader review of navigation and document completeness. Compare prior art and actual institutional workflows before claiming novelty or demand. Require preserved correctness under a preregistered margin, no added critical acceptances, meaningful usability and a repeatable benefit such as 20% lower median time. Reconsider the direction if neither correctness nor effort improves. Phase 6 has not started.
