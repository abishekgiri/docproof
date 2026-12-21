# Phase 2B handoff · restricted recognition

**Go for bounded representation research after approval. No-go for automatic acceptance.** One local recognizer produced 46 unverified candidates. The paired errors give useful representation fixtures. No model output was executed. No conversion, accessibility, verification, commercial or novelty claim is established. No Phase 3 work started.

## Evidence inventory

- [Predeclared protocol](phase2b-protocol.md), [checksums](phase2b-freeze.sha256), [24 references and crop links](recognition-dataset-manifest.json), [model hashes and sizes](recognition-model-manifest.json).
- [Measured results and individual reviews](phase2b-results.json), [separate synthetic mutations](recognition-mutations.json), [literature and alternatives](math-recognition-literature.md), [learning guide](../learning/math-recognition.md).
- Entry point and subprocess in src/docproof/recognize.py, explicit acquisition in scripts/setup_recognizer.py and isolated wheel lock in scripts/recognition-requirements.txt. Case generator, paired run and real smoke check in scripts/recognition_cases.py, scripts/evaluate_recognition.py and scripts/recognition_smoke.py. Offline tests in tests/test_recognition.py. Root plans, history, decisions, README, working rules and architecture updated. All prior uncommitted localization work retained.
- Local evidence under outputs/recognition. pilot/review.png has two cases across each row, reference on the left within each pair. pilot/manifest.json maps expression IDs to paths. run1 and run2 hold independent records and timings. The tracked report stores common model and configuration once, adds review judgments and separates missing records. Replay creates fresh machine records only. Review judgments belong to these observed outputs.

## Baseline and selection

Started at d606f78 with uncommitted 2A.1 work. Prior to source changes 87 tests passed, including 12 coordinate cases. Both checksum lists verified. The fresh historical replay matched 527 older files plus 942 Phase 2A.1 files and reproduced metrics except timing and memory. Original blueprint digest 117d7cc24825693d05ef37fdf76d718dcaaf1062f09f15a8d2a8f7f2b65fde0f unchanged. Reproduced the [previous study](phase2a1.md) on 171 expressions, 20 pages and 16 families. Of 94 final references, D achieved 81/88 precision (92.05%), 81/91 supported recall (89.01%) and 74/94 overall strict recall (78.72%). 71/81 complete, 35/45 critical components retained, 10/81 character proxy hits. These limitations motivated the pilot. No detector or padding algorithm changed.

The restricted 24-case scope supersedes the larger aspirational baseline in the blueprint. These are deliberately selected cases with known localization behavior from 14 authored documents. Five inline and 19 display. Six algebra including a standalone variable, four script, four fraction, four large-operator, three radical and three structure examples. Categories designate the main challenge. A nested radical fraction still counts once. Multiple expressions share a source. The pilot is neither a new localization holdout nor an estimate for arbitrary documents.

The authored LaTeX comes from notes.tex after removing fixture marks, retaining math grouping. ReportLab examples use manual visual transcription of drawing operations. I checked reference text against source and all rendered references before scoring. The same coding agent authored the fixtures, chose cases, ran inference and reviewed results. Human confirmation is pending. No references were altered in response to model output. The lab exponent is visually displaced, its grouping is inferred. The tilted B in register-1 shares a boundary with punctuation, so A used the isolated original drawing run. All other A crops use original rendered pages. Four white pixels were added outside each A rectangle. B used the exact saved PNGs with no repair, matching across all labels on each page before selecting cases. Two missing labels are glossary-11 and chains-1. All 22 available B crops carried warnings, 11 ambiguous and 11 possible contamination. Five failed complete containment. The worker saw PNGs only, never references or prompts.

## Hardware and model

Measured on one Apple M4 Pro arm64 Mac, 12 CPU cores, 24 GiB RAM, 16 GPU cores, Metal 4, macOS 27.2.1 build 26B131. About 19 GiB free initially. Default Python 3.13.1 with NumPy detected, project CPython 3.12.7. uv, pip, Homebrew and conda available. No PyTorch, TensorFlow, Transformers, MLX or ONNX Runtime found in the default interpreter during inventory. Runtime listed CPU, CoreML and Azure providers. Only CPU was selected. No cloud or GPU inference.

Chose MIT-labelled breezedeus/pix2text-mfr-1.5 revision 1cef9f0bdcd6a4c63df7de1311fb0894593340cc. Expected about 120 MB. Actual model payload 119,654,633 bytes, including 87,510,770 encoder and 32,026,253 decoder bytes plus six JSON files. Full per-file SHA-256 values are in the model manifest. Verified upstream LFS SHA-256 and Git blob identities for JSON before freezing local SHA-256. No hosted inference, pickle, remote scripts or custom operations. Model acquisition and optional wheels are separate. One inference environment contained 21 distributions, about 146 MiB on disk after use, 147,783,273 logical file bytes excluding symlinks at measurement. Wheel transfer was partly cached, exact network traffic unmeasured. The main environment stayed at 18 packages with NetworkX development-only. All spending $0.

ONNX Runtime 1.32.0, NumPy 2.5.5, tokenizers 0.23.3 and Pillow 13.0.0. Actual session signatures verified on the installed CPU wheel. No general document platform needed. UniMERNet Tiny was deferred over checkpoint and dependency concerns. Docling was unnecessary for the minimum pilot. No second-model comparison, consensus or ensemble. See the literature review for exact alternatives and limits.

## Observed performance

|Measure|A reviewed reference|B conditional on available|B end to end|
|---|---|---|---|
|Available|24/24|22/22|22/24|
|Nonempty, terminated inference|24/24|22/22|22/24|
|Raw exact|1/24 (4.17%)|0/22|0/24|
|Conservative normalized exact|10/24 (41.67%)|8/22 (36.36%)|8/24 (33.33%)|
|Mean normalized character edit|0.2195 over 24|0.2386 over 22|Undefined for missing images|
|Agent-reviewed faithful notation|22/24 (91.67%)|18/22 (81.82%)|18/24 (75.00%)|
|Critical mathematical errors among outputs|2/24|3/22|3 errors, 1 ambiguous, 2 absent|
|Inference failures|0/24|0/22|Two localization misses|

Only glossary-11 matched raw on A. A had 21 formatting-only differences. B had 18. Normalization deliberately retains braces and control-word boundaries. The review accepted unambiguous single-token grouping, equivalent cosine spelling, equivalent matrix fences, trailing row separators and alignment syntax when visible symbols and rows were preserved. It did not verify package compatibility or TeX compilability. Ambiguity earns no credit. No observed extra prose or numbering in the 46 decoded outputs, no empty strings, timeouts or cap hits. Maximum 52 generated tokens including EOS. No observed decimal, sign deletion, incorrect exponent, subscript, fraction reversal, integral limit or matrix dimension error in these outputs. Such errors remain possible.

Across the same 22 pairs, A had 20 reviewed successes and B 18. Eighteen strings were identical between A and B, including the same wrong operator. Four raw outputs differed, on quadrature-7, trig-6, lab-4 and switching-3. Eighteen pairs passed review in both, two failed in both and two passed only in A. A also passed the two absent B cases. Nine normalized exact matches on paired A versus eight on B. Complete B passed 16/17, incomplete B passed 2/5. A passing prediction on clipped material cannot restore source evidence.

|Case|Observed output or difference|Interpretation|
|---|---|---|
|register-1|A and B changed subtraction to a centered multiplication dot|Shared operator error. Short dash or stretch may contribute.|
|lab-4|A added an overline inside the square root. B inserted an unusual boldmath command within mathrm.|A adds structure. B remains ambiguous. The roof is clipped in B. No compilation attempted.|
|quadrature-7|A lower limit j=0. B lower limit 1=0.|Critical index substitution despite edit distance .05. Crop cuts through the lower limit.|
|switching-3|A ends with the third row =4. B stops at =4+0.|Last row absent in input and output.|
|lab-1 and chains-7|B recovered expected exponent and product limit despite partial clipping.|The model may infer missing strokes. No calibrated confidence.|
|rational-2|Both use single-token inner fraction arguments without braces.|Faithful by inspection despite exact-match failure.|

There are four additional end-to-end failures relative to A, including two missing inputs and two losses associated with clipping. Two shared hard cases persist on reviewed reference crops. This suggests a larger incremental burden from localization in this targeted sample. Margin, image dimensions, rasterization and selection differ. The design cannot establish general causal dominance.

The first timed A request took 431.092 ms including worker setup. Cold means a new worker, not an empty file cache. The second environment took 2690.848 ms cold. Median first-run warm wall time 89.132 ms over 45 calls, 89.076 ms for 23 warm A, 89.320 ms for 22 B. Slowest warm 197.863 ms. Peak worker ru_maxrss 520,667,136 bytes on macOS (about 497 MiB). This excludes the parent. Matching raw strings, IDs, preprocessing hashes, metrics and status across two environments for all 46 inferences and two missing records. Timing and RSS vary. No cross-platform guarantee.

A separate development smoke case trig-8 returned spaced digits for m=12. No tuning on pilot outputs. The actual processor changed aspect ratio on 45/46 images. Inspected resized examples covering scripts, negative dash, decimal, thin fraction and radical bars, matrix and a longer integral. Square stretch visibly narrowed long runs and left small strokes prominent. No pilot image exceeded 384 on either side. No accuracy claim for larger images or other preprocessing settings.

## Security and decision

The worker uses isolated Python mode, verified local files, no remote code and bounded PNG and generation settings. No OS sandbox, hard memory limit or network firewall. During initial ONNX API inspection the runtime reported telemetry ID persistence failure. Worker disables telemetry through the runtime API. This is not proof of network isolation. The interpreter path is executable configuration. Select only a trusted interpreter and trusted local directories. Treat arbitrary model files, PNGs, filenames, PDFs and output strings as untrusted. Never compile predictions directly. Official CDM deferred for lack of adequate rendering isolation. Keep raw images and caches local and ignored.

After explicit approval, Phase 3 should test a small allowlisted representation subset with bounded depth, input size, command count and expansion. Preserve raw tokens and roles for signs, indices, superscripts, fraction children, radical scope, limits and matrix cells. Fail visibly on unsupported commands. Compare faithful presentation trees against hand-authored cases before considering a MathML export. Validate every element and attribute and keep assistive technology testing separate. No symbolic simplification or automatic acceptance. The nine synthetic mutations are future fixtures only.

## Commands

Run from the repository root. Use a fresh output directory. The optional setup acquires licensed public artifacts only. Skip venv creation if already installed. The download script checks existing files and refuses a mismatch. The normal application does not download anything.

~~~sh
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
shasum -a 256 -c docs/research/phase2b-freeze.sha256

mkdir -p outputs/recognition
if [ ! -e outputs/recognition/env ]; then
  uv venv --python 3.12 outputs/recognition/env
fi
uv pip sync --python outputs/recognition/env/bin/python --only-binary :all: --require-hashes scripts/recognition-requirements.txt
uv pip check --python outputs/recognition/env/bin/python
.venv/bin/python -m scripts.setup_recognizer

run=$(mktemp -d outputs/recognition/replay.XXXXXXXX)
.venv/bin/python -m scripts.corpus "$run/pages"
cmp "$run/pages/manifest.json" docs/research/math-split-v2.json
.venv/bin/python -m scripts.robustness "$run/pages" "$run/dev" dev
.venv/bin/python -m scripts.robustness "$run/pages" "$run/final" final
.venv/bin/python -m scripts.recognition_cases "$run/pages" "$run/dev" "$run/final" "$run/cases"
cmp "$run/cases/manifest.json" docs/research/recognition-dataset-manifest.json
.venv/bin/python -m scripts.recognition_smoke "$run/dev/D/trig/p1-c8.png"
.venv/bin/python -m scripts.evaluate_recognition "$run/cases" "$run/results"
.venv/bin/python -m docproof.recognize "$run/cases/energy-3-A.png" --model pix2text --output "$run/candidate.json"
printf '%s\n' "$run"
~~~

Full regeneration uses the original system TeX Live 2026 and fonts. If the manifest differs, inspect the discrepancy before proceeding. For this workspace, the matching existing inputs are outputs/ink3, outputs/dev23, outputs/final23 and outputs/recognition/pilot. Run the last two Python commands with that pilot folder and fresh output names to skip fixture regeneration. The installed PDF CLI is frozen. The experimental module invocation preserves the historical code checksums.
