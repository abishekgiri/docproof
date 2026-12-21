# Phase 4 handoff · evidence-assisted verification

**Engineering complete for review. No-go for unattended release or a claim of practical workload reduction.** The combined method found 67 of 68 deliberate changes on supported fresh layouts. On automatic crops in the historical OCR pilot it flagged none of four incorrect predictions explicitly and withheld every prediction. A narrowly scoped human review study would be reasonable after separate approval. Phase 5 has not started.

[Predeclared protocol](phase4-protocol.md) · [Scope](verification-scope.md) · [Decision policy](verification-decision-policy.md) · [Literature](verification-literature.md) · [Research gap](verification-research-gap.md) · [Failure register](verification-error-taxonomy.md) · [Learning guide](../learning/verification-engine.md)

[Source definitions](verification-dataset-manifest.json) · [Fresh OCR records](verification-ocr.json) · [Frozen results](phase4-results.json) · [Post-study changes](phase4-recheck.json) · [Checksums](phase4-freeze.sha256)

## What the evidence supports

PDF character identities and positions offer useful checks without knowing the correct transcription. Geometry distinguished 13 supported mutations with equal symbol inventory, including swapped fraction arguments. Horizontal order supplied other distinctions. The primary evidence is from authored fixtures. No demonstrated superiority over simpler checks at matched workload on real OCR errors. No scientific priority, statistical guarantee, accessibility certification or commercial maturity established.

The [prior-art review](verification-literature.md) covers MathSeer native extraction, line-of-sight and symbol layout graphs, parser error correction, CDM, PA-CDM, OCR uncertainty, selective classification and existing conversion systems. These are established methods. The open question is whether a combination can reduce actual reviewer effort on independently sourced documents at an acceptable missed-error rate.

## Recovery and historical baseline

Started on main at `726388bb04c192a415e12e02cd9b31d666bae98a` with seven modified documentation files and fifteen untracked Phase 3 files. A clone alone would lose these changes. No tracked PDF, model binary or generated outputs found. Existing ignored files include source PDFs, paired crops, raw model runs and timing traces in outputs, plus virtual environments, bytecode and caches. No external checkpoint of the uncommitted state confirmed.

Recommended next checkpoint after explicit approval is a reviewed local commit of both milestones, keeping their freezes separate. An extra local `outputs/phase4/recovery.zip` stores only pending source and document changes, with a corresponding file list and SHA-256 sidecar. Same-disk storage cannot protect against device loss. Keep a separately authorized copy on independent storage. To recover, verify the sidecar, start from a fresh checkout of the stated commit, extract the verified archive into that checkout, inspect the diff including new files, reinstall and run the replay below. Recover private sources and model files separately from authorized originals. Rebuilding the model environment is optional for cached evaluation. Never overwrite a live damaged working tree during recovery.

**Include after review**

- README.md, AGENTS.md, PLANS.md, ROADMAP.md, PROGRESS.md, DECISIONS.md and docs/architecture/prototype.md.
- Phase 3 notation.py, mathml.py, math_evidence.py, math_convert.py and math_compare.py under src/docproof, its evaluation script and test, both math-representation guides, supported grammar, fixture manifest and phase3 report, protocol, results and freeze.
- Phase 4 src/docproof/source_region.py, verification.py and verify.py, scripts/verification_cases.py and evaluate_verification.py, tests/test_verification.py, docs/learning/verification-engine.md and the linked phase4 and verification research records including verification-inputs.sha256 and phase4-v1. These JSON files describe self-authored experiments.

**Exclude** outputs, recovery archives, private documents, generated PDFs and crops, model weights, environments, credentials, timing logs, caches and temporary directories. No commit, deletion of existing work, remote change or push performed.

Before implementation, locked baseline passed all 106 tests including 12 coordinate cases. Reproduced Phase 3 from a clean installation. 24/24 references and 45/46 predictions converted, 69/69 validated. 34/34 mutations distinguished, 10/10 hand-authored structures matched and 0/21 unsafe inputs admitted. Formatting stayed 16/18 due to cos/operatorname and bracketed matrix/bmatrix. All 197 files matched. Blueprint SHA-256 remained `117d7cc24825693d05ef37fdf76d718dcaaf1062f09f15a8d2a8f7f2b65fde0f`. Reviewed blueprint pp. 16–17. One recognizer is available with null confidence. No confidence or second-recognizer baseline was invented. Passing local checks never confers approval.

## Isolation and provenance

The preparer creates a separate job digest, receipt, PDF and PNG. It also writes labels and a lexically shuffled opaque-ID blind review map. A new process runs decisions from jobs without reading labels. Scoring starts only after all reports exist. Candidate generation necessarily uses author templates. Only the fixed candidate and observable source inputs enter verification. No reference tree, expected symbol, fixture name, mutation class, correctness, inferred manual crop completeness or annotation box enters the worker. The manually localized arm uses the actual supplied crop window. It is not an automatic localization test.

The CLI accepts a strict region-1 receipt, rather than arbitrary old recognition JSON that can contain answers. The trusted adapter checks archived source and crop hashes and projects records into the restricted schema. Retain an independently obtained digest of the receipt. It commits to the PDF digest, page number and index, raster rectangle, 144 dpi, border and crop status, derived region ID, input crop digest, raw candidate, model and revision, recognition schema and recomputed Phase 3 evidence digest. A supplied notation tree is forbidden. Rebuilding the record detects extra or missing fields, stale representations, incompatible revisions and changed relationships. Manual candidate inputs have their own origin. The original legacy run, model revision and case mapping remain in the separate research data.

The parent verifies the PDF and PNG bytes. Each installed Python worker starts with -I in a temporary directory containing only source.pdf. The receipt arrives via stdin. A file-open audit hook permits the source and interpreter trees, actively tests denial of an annotation read and excludes repository annotations from normal Python reads. The worker reopens the bounded source, recomputes page observations and reproduces the PNG bytes. The legacy masked register-1 A crop is the one exception. Its actual bytes match the producer digest but the original page cannot recreate the isolated mask. Integrity remains inconclusive and it cannot pass. No file path, answer digest used for lookup, or case tag influences a check. Tests replace extraneous annotations and reject reference arguments and fields. This is process and data separation, not an operating-system sandbox. A malicious producer controlling both the receipt and the pin could misattribute recognition. Hashes cannot authenticate a model execution or validate the PDF's character map.

## Evidence and algorithms

- Each native observation preserves PDFium character and text indices, raw scalar, glyph text, font and size, bounds, baseline origin, rotation, generated flag, mapping and rendering warnings. Document, page and region context is stored once. Keep inside, partial, nearby, unlocated and spacing classifications. Bound the neighborhood to 12 PDF units horizontally and 18 vertically beyond the crop. Outside records are counted, including unpositioned whitespace. Mark crossing by more than 0.55 units, neighbors within 4 horizontally and 5 vertically, nearby vertically aligned operators and intersecting images or partial objects. Reuse upstream adaptive status. Missing geometry, doubtful mappings, nonpainting modes, duplicate origins, possible confusable letters, bold styles and rotation restrict use. This local guard can miss entire rows outside its reach.
- Project ordered Phase 3 roles with node IDs, code point spans, ancestry and sibling numbers. Keep multiplicity, split numerical display runs, retain decimal points, explicit delimiters and significant operators. Use Phase 3 Greek and operator aliases and map ASCII math hyphen to minus. No compatibility folding of x and ×, l and 1, O and 0, bold and ordinary variables. Structural commands do not supply fictitious native glyphs. Inventory can consequently disagree on roots, styled text or vector-only marks. The full raw and versioned representation remains reproducible.
- Baseline A tests syntax and internal Presentation MathML validation. B contrasts multisets on available glyphs. C sorts by horizontal origin only on a supported line. A unit edit matrix traces one optimum with character indices and notation spans, counting tied paths up to two. Ties are inconclusive. D combines inventory, order and spatial checks. E enforces scope, visibility, integrity and boundaries, downgrading unreliable contradictions to review. An unsupported expression cannot be accepted. E-strict adds a unique-symbol linear restriction. All-review provides the zero-coverage comparison. A–D are counterfactual research baselines only.
- Use maximum observed font size as em. Propose a linear run for baseline spread ≤0.10 em, consecutive x gaps between 0.08 and 1.7 em and glyph sizes at least 0.86 em. For two-glyph scripts, require the second glyph smaller than 0.86 em, vertical displacement 0.16–0.95 em and x gap between 0.12 and 1.45 em. Check identity and direction. A single thin path at least 0.5 em wide and at most 0.18 em tall between two complete linear groups suggests a fraction. Compare membership within one unit of its ends. Nested stacks remain uncertain. Group row origins within 0.14 em. For a radical, compare the proposed under-bar run. For a mapped large operator, inspect smaller characters within 1.6 em horizontally above or below its origin. These are hypotheses. Complex checks can flag specific discrepancies, never pass a complex case automatically. Column correspondence and exact root indices remain incomplete.
- Reports join each check to source indices, candidate paths, ordered edits, diagnostic differences and region geometry. SATISFIED applies only to the specific observation. INCONCLUSIVE, NOT_APPLICABLE and UNSUPPORTED remain distinct. Review original pixels and any changes separately. No prediction is rewritten. Render comparison was deferred. Font and layout differences and tiny signs compromise pixel scores. Local overlays outline source boxes in blue, problems or neighbors in orange and missing symbol values in red. These outlines can include multiple occurrences. Use JSON for precise role evidence.

## Dataset and leakage controls

60 new distinct single-expression PDFs, 12 with inline context and 48 display windows, from ten self-authored families. Two development families (12 sources) and eight final families (48). Source, formatting control, both mutations and fresh OCR output stay together. Each source has a hand-specified PDF drawing independent of the Phase 3 parser. Fixed isolated windows supply localization. The templates use common fonts, limited spacing, repeated layout patterns and shared software. No claim of independent human adjudication.

The 120 mutations include swapped order and roles with the same inventory, identity and sign changes, Greek, decimals, delimiters, scripts, limits, radicals, arrays and omitted rows. Separate 60 faithful and 60 formatting controls. Most formatting changes are small. The final supported group comprises 34 sources from seven families, yielding 68 faulty and 68 faithful cases. The other 14 final sources test complex or degraded evidence. Real recognition used 60 new local Pix2Text MFR 1.5 inferences plus 46 preserved predictions. Missing B crops glossary-11 and chains-1 remain two additional pipeline opportunities. Total verification jobs 346.

The same agent authored controls and reviewed raw predictions against sources. Before final scoring, ten fresh OCR outputs with uncertain typography or structure were left unlabeled. Styling commands alone do not determine a label. These cases count toward workload but not error denominators. Fresh OCR errors were not independently severity-rated. The prior lab-1 grouping was ambiguous and its clipped automatic prediction retained the historical faithful label. Neither passed E. Excluding lab-1 changes A correct acceptance to 2/21 and B to 0/17.

## Frozen outcomes

Each metric in [results](phase4-results.json) is a numerator and denominator. Null with zero means undefined. Critical synthetic labels include every deliberate change. Review workload includes mismatches, review, unsupported and failed. Passing means only CHECKS_SATISFIED_WITHIN_SCOPE.

|Final supported method|Explicit detection|Precision|False mismatch|Incorrect passed|Risk among passed|Coverage|Correct passed|Review|
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|A syntax|0/68|—|0/68|68/68|68/136|136/136|68/68|0/136|
|B inventory|46/68|46/46|0/68|22/68|22/90|90/136|68/68|46/136|
|C linear order|37/68|37/37|0/68|0/68|0/40|40/136|40/68|96/136|
|D spatial combination|67/68|67/67|0/68|0/68|0/68|68/136|68/68|68/136|
|E with quality|67/68|67/67|0/68|0/68|0/68|68/136|68/68|68/136|
|E-strict|67/68|67/67|0/68|0/68|0/32|32/136|32/68|104/136|
|All review|0/68|—|0/68|0/68|—|0/136|0/68|136/136|

The last three policies give the discrete risk–coverage curve ordered from 0/136 (risk undefined), through 32/136 (0/32), to 68/136 (0/68). No calibrated continuous threshold. E intercepted 68/68 critical mutations, explicitly identifying 98.53%. One moved-parenthesis case produced tied edit paths. With 1,000 grouped bootstrap resamples of the seven supported families, the descriptive 95% recall range was 95.59–100%. Other metrics can have degenerate ranges because all sampled units shared an outcome. Zero observed risk is not an upper bound on future risk.

|Frozen primary E population|Pass|Mismatch|Review required|Unsupported|Failed|Workload|
|---|---:|---:|---:|---:|---:|---:|
|Final mutations|0|76|7|13|0|96/96|
|Final correct controls|35|0|3|10|0|13/48|
|Final formatting controls|35|0|3|10|0|13/48|
|Unreliable family, subset|2|2|12|8|0|22/24|
|Fresh OCR development|0|1|0|11|0|12/12|
|Fresh OCR final|8|0|1|39|0|40/48|
|Archived A manually localized|2|0|20|2|0|22/24|
|Archived B automatic|0|0|21|1|0|22/22|
|B including two missing|0|0|23|1|0|24/24|

Across all 192 final synthetic cases, D caught 90/96 but falsely flagged 8/96 correct controls. E caught 76/96, with 0/96 false mismatches. Coverage 74/192 versus 70/192 is comparable by the protocol. Quality reduced both false alarms and explicit recall. Against A and B, E did not operate within the five-point coverage margin on the supported comparison. No matched-workload improvement established. Of 22 supported inventory misses, 13 were exposed by spatial relationships, eight by order and one required review. The final control rate includes two untrustworthy quality passes detailed below.

### Natural results

- Archived A had two errors, both critical, zero explicit E mismatches, 2/2 intercepted, 0/2 falsely accepted, 0/22 false mismatch, 2/22 correct passed (grid-4 and lecture-6), risk 0/2. B had four errors including three critical, zero explicit, 4/4 intercepted, 3/3 critical intercepted, 0/4 falsely accepted, 0/18 false mismatch and no passes. Precision undefined for both. B risk is undefined. Syntax would have passed three B errors and inventory would have passed one. Inventory also falsely flagged nine correct B predictions. D passed five correct B cases but falsely flagged nine. E's abstention removed those false mismatches at a cost.
- Both register-1 predictions contain a dot for a minus. Inventory and order detect it but partial punctuation contaminates membership. E reviews. The quadrature-7 lower-limit substitution causes inventory disagreement, with unreliable large-operator mapping. E reviews. Lab-4 A shows radical disagreement with a partial path, B rejects boldmath. Switching-3 B matches two rows inside the crop. Only uncertain boundaries and nearby content warn about the missing third row. The [failure register](verification-error-taxonomy.md) ties symptoms to actual evidence.
- Fresh development OCR had four labeled errors, one detected (6.2r changed to 6.2κ) and three unsupported. Final OCR had 30 correct, eight incorrect and ten uncertain. E caught 0/8 explicitly, withheld 8/8, had 0/30 false mismatch, 8/30 correct acceptance, 0/8 false acceptance and 0/8 observed selective risk. All eight errors were outside supported processing. Even A passed none of these eight errors and passed 13 correct cases. E supplied no measured incremental error detection on these outputs. No deployment-level risk inference from automatic abstention.

### Hypotheses and safety correction

H1 and H2 have restricted synthetic support. H3 was only partly supported. PDFium collapsed duplicate overlaid text into one run and E passed both faithful variants of that source despite unresolved source quality. No recorded failed mandatory check passed, yet a missing safeguard escaped. Preserve this adverse result. H4 lacks support at matched workload against A and B. H5 met the preliminary synthetic correct-acceptance target, with no evidence for automatic-crop workload reduction. A Pass on correctly transcribed duplicate text was an unsafe routing decision, even though it was not an incorrect transcription.

After the frozen run, an integration test exposed this blind spot. The source adapter now independently enumerates text-object bounds and flags exact coincidences. Region 1.1 changed quality on five trials, moving two passes and two mismatches to review. The OCR case remained unsupported. All 24 unreliable-family trials are now withheld. Development rerun across final synthetic cases gave 74/96 explicit, 96/96 intercepted, 68/96 correct passed, 124/192 workload. All supported-stratum and pilot decisions stayed unchanged. **The entire final split is retired for subsequent tuning.** See [post-study delta](phase4-recheck.json). Fresh, independent families are required to evaluate that correction.

## Runtime, validation and limits

Frozen run on macOS CPython 3.12.7. Median parent wall 104.45 ms including process startup, worker 21.48 ms, source extraction and rendering 19.90 ms, receipt and repeated parse about 0.39 ms. Incremental check medians were 21.88 μs inventory, 0.63 μs order including skipped alignments, 15.02 μs spatial and 15.17 μs quality, completeness and decision bookkeeping together. Methods shared one pass, so these are not standalone latencies. Median report 8,097.5 bytes, maximum 33,355. Peak worker RSS 60,506,112 bytes. 312/346 jobs had usable character quality before scope and boundary checks, 307 after the safeguard. Zero processing failures on the 346 study inputs. Timings and RSS remain in local measurements.json.

Original 20 MB PDF, 20-page, 20,000-character, 5,000-object, 16-million-pixel page and 30-second child limits retained. One candidate, PNG ≤4 MB, ≤2 million pixels and 4096 per side, receipt ≤128 KiB, 256 nearby observations and notation nodes, 64 nearby objects, 128 source and candidate symbols per side, 129 by 129 DP cells, up to 256 edit steps, eight check records, report ≤1.5 MB. Existing parser limits apply. No untrusted model, generated TeX, network, upload or public service. No kernel sandbox, cryptographic producer authentication, document coverage guarantee or dependable detection of all hidden, rotated, vector or raster content.

Validation ran the commands below including package consistency, 117 tests (106 prior and 11 new), no skips, 12 focused transforms, Ruff, formatting, strict mypy across 54 source files and diff checks. Standalone mypy on one test file resolved untyped installed imports. The required full-tree command resolved local definitions and passed. Earlier duplicate integration failure was corrected as described. Replayed inspection, rendering, text extraction and localization, 527 earlier assets and 942 robustness files, fixed and adaptive crops, matching pilot directories, real CPU inference on energy-3-A, math conversion and all 197 Phase 3 files. Frozen and updated versions each reproduced 346 deterministic reports, 346 overlays and their own summary bytewise in fresh local installs. Timing excluded. Same host and cached dependencies, no portability assertion.

No new runtime or development dependency. Existing pypdfium2 5.15.2, Pillow 13.0.0, ReportLab 4.5.1 (development, BSD-style), optional MIT-labeled Pix2Text MFR 1.5 revision `1cef9f0bdcd6a4c63df7de1311fb0894593340cc`. Preserve PDFium third-party notices and existing optional model license review. Total financial spend $0.

## Replay

From the repository root with uv. Use fresh destinations, since the commands protect existing evidence.

```sh
uv sync --locked --no-editable --reinstall-package docproof --python 3.12
uv pip check
.venv/bin/python -m pytest -q
.venv/bin/python -m pytest -q -k test_transform
.venv/bin/ruff check .
.venv/bin/ruff format --check .
.venv/bin/mypy src tests scripts
git diff --check
for milestone in phase2a phase2a1 phase2b phase3 phase4
do
  shasum -a 256 -c "docs/research/$milestone-freeze.sha256"
done
```

This workspace already has outputs/ink3 and outputs/recognition/pilot. If both are absent in a new checkout, recreate them from the historical authored sources with the same TeX environment as [Phase 2A.1](phase2a1.md). No generated recognition text is compiled.

```sh
.venv/bin/python -m scripts.corpus outputs/ink3
.venv/bin/python -m scripts.robustness outputs/ink3 outputs/dev23 dev
.venv/bin/python -m scripts.robustness outputs/ink3 outputs/final23 final
.venv/bin/python -m scripts.recognition_cases outputs/ink3 outputs/dev23 outputs/final23 outputs/recognition/pilot
```

To replay the current region-1.1 development check with cached OCR, start at the repository root.

```sh
work=$(mktemp -d outputs/check.XXXXXXXX)
.venv/bin/python -m scripts.verification_cases "$work/inputs" outputs/ink3 outputs/recognition/pilot
(cd "$work/inputs" && shasum -a 256 -c ../../../docs/research/verification-inputs.sha256)
.venv/bin/python -m scripts.evaluate_verification decide "$work/inputs" "$work/reports"
.venv/bin/python -m scripts.evaluate_verification score "$work/inputs" "$work/reports"
.venv/bin/python -c 'import hashlib,json,sys; assert hashlib.sha256(open(sys.argv[1],"rb").read()).hexdigest()==json.load(open("docs/research/phase4-recheck.json"))["results_sha256"]' "$work/reports/results.json"
```

The original `--fresh` acquisition used the same verification_cases command with a different fresh output directory and the optional [recognition installation](phase2b.md). Its machine predictions precede author labels. Use frozen verification-ocr.json for scored replay. To reproduce the original study exactly, restore the v1 adapter **only in a disposable source copy**. The original checksum list is retained, and the current freeze pins both versions.

```sh
base=$PWD
scratch=$(mktemp -d)
cp -R pyproject.toml README.md uv.lock src scripts stubs docs .gitignore "$scratch"
(
  cd "$scratch" || exit 1
  cp docs/research/phase4-v1/source_region.py.txt src/docproof/source_region.py
  shasum -a 256 -c docs/research/phase4-v1/original.sha256
  uv sync --locked --no-editable --reinstall-package docproof --python 3.12
  .venv/bin/python -m scripts.verification_cases inputs "$base/outputs/ink3" "$base/outputs/recognition/pilot"
  .venv/bin/python -m scripts.evaluate_verification decide inputs reports
  .venv/bin/python -m scripts.evaluate_verification score inputs reports
  cmp reports/results.json docs/research/phase4-results.json
)
```

### One case from this workspace

```sh
p=outputs/phase4/inputs/00d5e476e7b42ad1
.venv/bin/python -m docproof.verify --source "$p/source.pdf" --crop "$p/crop.png" --recognition "$p/receipt.json" --receipt-sha256 a26736aefb40d8a465ea2a2cf6779bad7152f853715dfd43faf7983b74330900
```

Append `--output` and an unused file path to save. Exit 0 indicates a completed decision including mismatch or review, 1 a failed process or integrity check with evidence and 2 usage or output failure. Direct CLI demonstration in outputs/phase4/example.json and failed pin in invalid.json. Raw OCR is never corrected.

Find examples by ID in outputs/phase4/recheck and corresponding inputs. Use 08b8bff4b34cbaef for a successful simple expression, 3a50b3fd4104cf46 for changed exponent, 82694de38f67853c for operator, 4f1d0749d2619c98 for subscript, 00d5e476e7b42ad1 for swapped fraction, 69aea0b89122ff11 for missing upper limit, 17b85333dec742f8 for radical scope and a163e6760836e06b for missing row. See the failure register for uncertain and unsupported examples. Original frozen files are in outputs/phase4/run. Keep only the blind manifest and its referenced crops in any future blinded study.

## Proposed Phase 5 only

Build a local reviewer-facing draft with semantic HTML sections, native headings, ordered paragraphs and validated Presentation MathML tied to source hashes, page links and region crops. Include a document coverage summary and a keyboard-accessible list of unresolved items. Present short textual warnings adjacent to affected math with optional details for evidence and raw OCR. Do not depend on color, hover, image-only overlays or repeated intrusive alerts. Keep uncertain material labeled as a candidate and prevent a release view from representing it as approved.

Store reviewer actions and corrections separately with identity, timestamp, previous version and source links. Reparse, regenerate and recheck each correction. Only explicit human approval changes its review state. Version each export and preserve gaps. Test reading order, skip links, focus return, zoom, keyboard-only correction, screen reader math navigation and braille with intended users. Compare all-review and assisted workflows using blinded crossover tasks, minutes per expression, critical misses, correction quality and user-reported effort. Use new permitted families and adjudicated labels. Do not promise labor savings or publish an approved accessible document from these experimental statuses.

**Gate** — Conditional go for a human-review feasibility study with fresh evidence after approval. No-go for unattended acceptance. The scoped structural result justifies investigation. Practical value on natural errors remains unproven.
