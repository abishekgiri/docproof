# Development history

## 2026-12-19 · Phase 0

1. Inspected empty non-Git directory and Mac tools. Read all 32 pages via Poppler layout extraction, inspected rendered architecture diagram, reviewed official technical sources. Preserved original in Downloads.
2. Wrote feasibility, design, gates and plan. Initialized local main branch, no commit or remote. Configured Python package and CLI. Sandbox initially denied .git and uv cache writes. Authorized retry succeeded.
3. Editable install failed on import because Python skipped .pth files. Switched to explicit wheel reinstall. README commands succeeded both here and in a clean temporary source copy with a new environment. Version 0.0.1, help and no-argument output correct. Dependency check compatible, pytest 8/8 in 0.37 s and 0.36 s respectively, Ruff lint and formatting passed, strict mypy passed on three files.
4. No paid services, document processing, dataset, model evaluation or AT tests. Unresolved risks include parser isolation, reliable coverage, model terms and reviewer workload. Phase 0 stops for review. Next proposed task after approval is a self-authored five-equation reference page and bounded ingestion failure tests.

## 2026-12-19 · Phase 1A

1. Phase 0 approved. Reproduced all eight tests (0.32 s), help/version, locked reinstall, dependency check, lint, formatting and strict typing. Confirmed the external Downloads blueprint hash against the research record. No baseline discrepancy.
2. Added PDFium, Pillow, fixture tools, subprocess CLI, immutable evidence, geometry and failure tests. Generated 12 synthetic inputs and two known-region overlays. Corrected initial Ruff default/import findings and a stub call mismatch. Original test file unchanged.
3. After version upgrade uv pip check detected stale duplicate 0.0.1 metadata lacking RECORD. Preserved it under .venv/phase0-backup. Reinstalled 0.1.0. Both working tree and fresh temporary copy passed README commands. 53 passed (1.99 s and 3.46 s), zero skips, 17 packages compatible, lint and formatting passed, strict mypy clean on 10 files including scripts. Timeout and read denial are simulated. Real parser, password, render and output tests ran.
4. Verified all four rotations at scales 1, 1.25 and 2 with crop offset. Forward tolerance one pixel, inverse tolerance 0.51/scale canvas units. Inspected normal and rotated overlays and actual 840 × 1320 CLI image. Five formulas aligned. Repeated inspect matched document.json byte for byte. Render metadata matched inspection. PNG verified with Pillow. Poppler listed three unembedded standard fonts despite cache warnings.
5. Fixture SHA-256 before, after and clean reproduction was d53b221067c4e3762f70d61c5738f779fca43b354f729ca65ba2b750aabd9f84. PNG digest d15cc46decd2e9554f00e714f344042015ef383f2cffba4ebe951489c1c3e356. Blueprint unchanged. No spending, commits or remotes. Security sandbox and cross-platform fidelity untested. Await review before proposed 1B text block work.
