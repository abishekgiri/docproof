# Technology review · Phase 0

## Adopted

Use installed CPython 3.12 for alignment with blueprint p. 11 and a single reproducible target. The default 3.13 remains untested here. Local Git only. Use uv with its matching uv_build backend for a lockfile and environment in one workflow. Standard venv plus pip is viable but would require a separate locking procedure. Use a normal wheel because this Mac skipped editable path files. See [setup](docs/setup.md).

Use argparse and importlib.metadata from Python for argument errors and one version source. No need for a CLI framework, configuration secrets, logging subsystem or runtime packages. Use pytest for parameterized process tests, Ruff for lint and formatting, strict mypy for signatures. All ran locally on arm64 without GPU setup. Development tools are isolated from the installed application. No distribution license chosen. Audit build tools and notices before redistribution.

## Future selection, subject to approval

The linked project documentation and package listings are evidence of functionality and licensing, not comparative accuracy. Resource estimates below are qualitative. No future package, model, macOS wheel, throughput or memory benchmark was tested. Before adoption check release activity, maintained Python and arm64 support, advisories, transitive licenses, model rights and offline operation on the exact pinned revision. Measure cold and warm CPU time, peak RSS and failure rate on the same fixtures. Block adoption if unpatched or unsupported.

|Candidate and primary reference|Install and resource expectations on Mac|Decision and risk|
|---|---|---|
|[pypdfium2](https://pypdfium2.readthedocs.io/en/stable/readme.html) Apache-2.0 or BSD-3-Clause wrapper|Try binary wheel, add Pillow for PIL export. CPU raster memory scales with pixels|First Phase 1 trial for rendering and text geometry. Audit bundled PDFium and third-party notices. Isolate native parser and test rotation and glyph mapping|
|[pypdf](https://pypi.org/project/pypdf/) BSD-3-Clause|Python install, no raster pipeline needed for metadata. Decoded streams can grow|Metadata fallback, cannot alone provide rendered crop evidence|
|[pdfplumber](https://github.com/jsvine/pdfplumber) MIT|Python package plus dependencies, character objects increase memory|Compare text grouping if needed. Reading order and equation grouping require inspection|
|[PyMuPDF](https://pymupdf.readthedocs.io/en/latest/about.html) AGPL or commercial|Native wheel, CPU raster and parser risks|Alternative integrated geometry and rendering. Defer pending copyleft obligations or commercial approval|
|[Docling](https://github.com/docling-project/docling) MIT code, [formula enrichment](https://docling-project.github.io/docling/usage/enrichments/)|Separate Python environment and model downloads, potentially high CPU and RAM|Phase 2 baseline for LaTeX on detected formulas. Inspect structured provenance and misses. Review weights independently and disable remote processing|
|[Mathpix](https://mathpix.com/pricing/api) proprietary|API client, remote compute, metered cost|Excluded. Retention and transfer need explicit authorization, pricing review and permitted samples|
|[latex2mathml](https://pypi.org/project/latex2mathml/) MIT|Python package, bound token and tree growth|Phase 3 subset trial against authored trees. Conversion alone cannot sanitize XML or guarantee correct grouping|

Reconsider Pix2Text, LaTeX-OCR or UniMERNet only if a second local recognizer improves diversity. Audit each checkpoint before loading. Compare authored LaTeX via LaTeXML or Pandoc separately, with sandboxed source handling. Defer lxml until validation needs justify native dependencies. SymPy simplification could erase transcription differences. Defer MathJax pending native navigation results, veraPDF until PDF output, FastAPI and SQLite until a demonstrated multi-step review need. These alternatives have no installation or licensing clearance.

For future ingestion follow [OWASP layered controls](https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html) and the [prototype contracts](docs/architecture/prototype.md). This describes Phase 0. See the Phase 1A decision below for changes.

## Phase 1A · installed on arm64 CPython 3.12.7

Selected [pypdfium2 5.15.2](https://pypi.org/project/pypdfium2/) for one local parser, renderer and matching coordinate transform. The installed py3-none-macosx_13_0_arm64 wheel loaded PDFium 159.0.8149.0. Pin the tested helper API and use narrow local stubs because this wheel lacks typing metadata. Recheck them on upgrades. Follow the [API](https://pypdfium2.readthedocs.io/en/stable/python_api.html) for serial use, explicit lifetime management and bitmap position conversion. Prefer 20 pages per blueprint p. 8 and 144 DPI for two pixels per standard point. At 16 million pixels one four-channel bitmap alone can take 64 MB. This cap is provisional, not performance calibration.

The [upstream project](https://github.com/pypdfium2-team/pypdfium2) offers BSD-3-Clause or Apache-2.0 for the wrapper. PDFium uses BSD-style terms. The wheel's licenses/BUILD_LICENSES includes separate notices for image codecs, FreeType, HarfBuzz, ICU, Abseil and other native components. These include BSD, Apache, FreeType, ICU, zlib and codec-specific terms. Retain applicable notices and attribution with redistribution. Bundled notice sets cover multiple build variants. No blanket commercial distribution clearance is implied.

[Pillow](https://pypi.org/project/pillow/) 13.0.0 (MIT-CMU) encodes PNG and draws test overlays. Preserve its bundled codec notices too. Development only dependencies are [ReportLab](https://pypi.org/project/reportlab/) 4.5.1 (BSD) for deterministic page generation, types-reportlab 5.1.0.20261217 (Apache-2.0) for type checking and charset-normalizer 3.5.3 (MIT) pulled by ReportLab. The stub package has a different version line, so real integration tests exercise the methods used. Versions and hashes are locked with [uv](https://docs.astral.sh/uv/).

[OWASP upload guidance](https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html) motivates layered screening. [OWASP rendering guidance](https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Document_and_Media_Rendering_Cheat_Sheet.html) motivates a disposable worker and stronger controls before exposure to arbitrary uploads. Security review, resource benchmarking and OS isolation remain open. No additional parser or OCR model is needed for this phase.

## Phase 1B · 0.2.0

Keep pypdfium2 5.15.2, PDFium 159.0.8149.0 and all other project dependencies unchanged. No new license or commercial service. Reuse ReportLab's built-in PDF font references and Pillow's bundled default font for raster labels. Synthetic fixture files are local research materials, with no new external distribution license.

Read the [Python API](https://pypdfium2.readthedocs.io/en/stable/python_api.html), [PDFium header](https://pdfium.googlesource.com/pdfium/+/main/public/fpdf_text.h) and [pypdf extraction discussion](https://pypdf.readthedocs.io/en/stable/user/extract-text.html). Probed the installed wrapper and ctypes signatures. get_textpage() provides count_chars(), get_text_range(index=0,count=-1,errors=...), get_text_bounded(left,bottom,right,top,errors=...) and get_charbox(index,loose=False). The two extraction paths can disagree. Preserve both with surrogatepass. Never zip raw text with records.

Native probes and tests used FPDFText_GetUnicode, IsGenerated, HasUnicodeMapError, GetTextIndexFromCharIndex and GetCharIndexFromTextIndex with a text handle and index. The latter two are available in this wheel even if absent from a particular header. Also checked GetFontInfo with a bounded name buffer, GetFontSize, GetCharOrigin with double output pointers, GetCharAngle, GetTextObject and FPDFTextObj_GetTextRenderMode. Generated CRLF has no ink area in the tests. Font size is a nominal value. The angle describes orientation, not language direction. No numeric sentinel is silently promoted to a successful Boolean lookup.

Use transparent geometry rules to create an inspectable baseline. A fresh process avoids shared concurrent PDFium state. Keep transformations in one renderer via an optional drawing callback. [W3C PDF3](https://www.w3.org/WAI/WCAG21/Techniques/pdf/PDF3) and [Meaningful Sequence](https://www.w3.org/WAI/WCAG22/Understanding/meaningful-sequence.html) motivate recording order separately from accessibility claims. No tag-tree, screen reader or focus assessment occurred.

## Phase 2A · 0.3.0

Keep the existing dependencies and notices. Rule-based candidates expose raw support and permit direct comparison to a simple whole-line baseline. No externally licensed training data or models were introduced. Localize is an additional CLI command. Keeping annotation files in the evaluation script prevents label access in the detector. The additive score is inspectable but uncalibrated. Low scores are not evidence that content is nonmathematical.

Use PDFium top-level path and image bounds alongside the existing text records. A path envelope is not a semantic fraction bar. Require text above and below a short, thin path before joining. Retain original boxes and unmodified source text in schema 2.0. Padding moved from 8 to 10 pixels after development inspection. Geometric containment improved but neighboring characters can enter crops. Keep this choice frozen for the reported comparison. See [the protocol](docs/research/math-annotation-guidelines.md) and [the results](docs/research/phase2a.md).

## Phase 2A.1

Preserve v1 code, version and CLI defaults. Identify opt-in experiments by schema 2.1 and checksums. Use independent authored mask renders to avoid defining truth from detector geometry. Keep raw source immutable. Choose NetworkX 3.7 as a locked dev dependency only, BSD-3-Clause with attribution and disclaimer retention required for redistribution. A narrow local stub covers the two calls. No new runtime dependency. Use existing TeX Live for trusted fixtures only. No font, binary, benchmark, model or dataset distribution rights assumed. See [tradeoffs](docs/research/localization-robustness-literature.md). Recommend a restricted reference-crop recognition pilot pending approval.

## Phase 2B

Select the MIT-labelled Pix2Text MFR 1.5 ONNX artifacts. Keep the frozen main CLI and package metadata byte-compatible. Use the separate docproof.recognize module and a hashed optional wheel environment. Direct CPU sessions avoid a PyTorch stack. ONNX Runtime is MIT, NumPy BSD-3-Clause, tokenizers Apache-2.0 and Pillow MIT-CMU. Review accompanying binary and transitive notices before redistribution. No model files in Git. Defer UniMERNet Tiny and official CDM. See [selection and supply-chain analysis](docs/research/math-recognition-literature.md). Transcript review is separate from exact string comparison. Preserve omissions and uncertainty.

## Phase 3

Use Python 3.12 standard library dataclasses, regular expressions, JSON and ElementTree. A single restricted recursive-descent parser preserves spans and observed notation. XML layout reuses the resulting ordered roles. The first converter tested, MIT latex2mathml 3.81.1, accepted a one-argument fraction and unknown commands. Its second parsing pass would require reconciliation. Defer pylatexenc context adaptation, avoid SymPy simplification and leave MathJax to later access testing. See the [probe and sources](docs/research/math-representation-literature.md). No dependency or package version change. Keep the conservative v1 differences for operator names and bracketed matrices visible, including the missed formatting target. Make no decision about source fidelity from canonical agreement.

## Phase 4

Reuse PDFium, Pillow and the locked parser. Use an independently pinned evidence receipt, ordered dynamic programming on single baselines, multiset contrasts and explicitly bounded spatial hypotheses. Keep the labels outside the child. Use abstention and case counts instead of a numerical confidence score. Skip render similarity and a second OCR engine. The pilot does not support unattended deployment. After the v1 study a repeated text-object test exposed duplicate suppression. Preserve the original source adapter and results, flag exact coincident text bounds in region-1.1 and retire the final split. No dependency changes.

## Phase 5

Keep region-1.1 frozen. Show discrepancies even when uncertainty governs routing. Require a separate explicit decision after a changed valid proposal. Replay source-bound events and regenerate math at export. Use a supplied reading map for the narrow complete examples and partial drafts for unknown placement. Separate simulation at the package and export boundaries. Keep human outcomes unknown until independent review. Use optional offline browser tooling and a matched baseline. See [Phase 5](docs/research/phase5.md).

## Phase 6A decision

Keep the frozen system as an error-analysis benchmark. The external sample showed sparse localization and no explicit natural-error detections. No automatic approval, commercialization, effectiveness claims or participant work. Separate the cost of review from comprehension, and source provenance from label independence. Require fresh data after any repair. See [progression gates](docs/research/phase6a.md).

## Phase 6A.1 decision

Stop the tested visual verification approach. Rendering added zero true warnings over a leading-script rule on the fixed retrospective split. Independent reference truth remains unavailable. Preserve production routing and the existing benchmark unchanged. [Evidence and limitations](docs/research/phase6a1.md).

## Final research closeout

The owner approved the NO-GO. Stop the current visual mathematical verification approach. No Phase 6B or human study. Preserve the existing software and evidence. [Final summary](docs/research/final-research-summary.md).
