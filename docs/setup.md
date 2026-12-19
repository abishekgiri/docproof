# Local setup record

Inspected macOS 27.2.1 arm64, Git 2.53.0, default Python 3.13.1, selected CPython 3.12.7, uv 0.11.1. Local Poppler tools were used for research only. See [README](../README.md) for commands. uv.lock records development dependencies including pytest 9.2.0, Ruff 0.17.8 and mypy 1.20.2. Build backend range is in pyproject.toml. No GPU required.

Python verbose import output reported skipped hidden .pth files with the initial editable installation, causing ModuleNotFoundError. Use the documented non-editable reinstall after every source or metadata change, including before tests. A plain uv run can resync into editable mode. Invoke .venv/bin tools directly. If the command goes missing, repeat the README sync and check the version. Sandbox permission was required for Git initialization and uv cache access here.

## Phase 1A

Use the README reinstall procedure. If uv reports duplicate distributions, inspect site-packages before changing anything. This run found a stale 0.0.1 metadata directory containing only suffixed duplicate files. It was preserved in .venv/phase0-backup outside the package search path. The cause of the duplication is unknown. A fresh environment showed no duplicates.
