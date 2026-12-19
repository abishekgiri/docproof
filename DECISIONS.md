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
