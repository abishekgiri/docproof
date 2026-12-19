# DocProof working rules

Help blind and low-vision readers access faithful STEM notation. Read README, PROGRESS, PLANS, DECISIONS and the relevant docs before edits. Phase 1A ends at review. Keep PDFium serial in the subprocess, keep raw documents local, preserve exclusive output creation and version the JSON contract. Maintain the narrow PDFium stubs against the locked release. Obtain explicit approval before each later phase, major architecture changes, paid services, destructive actions, commits, external contact, publication, remotes or deployment.

Keep typed Python 3.12 code in src/docproof. CLI handles arguments only. Add adapters, source records, conversion, evidence checks and presentation separately as approved. Preserve raw evidence and uncertainty. Never infer correctness from agreement, algebraic equivalence or rendering. Only humans confirm. No accessibility or novelty claims from smoke tests.

Use permitted data locally. Never commit secrets, private inputs, crops, sensitive logs or model artifacts. Never send documents externally without authorization. Treat input as hostile, bound resources, isolate parsers, disable active content, escape output and fail explicitly. When processing exists, use structured logs with opaque IDs and error codes only.

From the repo root rebuild after changes with `uv sync --locked --no-editable --reinstall-package docproof --python 3.12`. Run `uv pip check`, `.venv/bin/python -m pytest -q`, `.venv/bin/ruff check .`, `.venv/bin/ruff format --check .` and `.venv/bin/mypy src tests scripts`. Include negative cases. Record actual failures, fixes and results in PROGRESS. Keep instructions, decisions and learning notes synchronized. Follow docs/research/assessment.md for experiments. Stop at the approved gate.
