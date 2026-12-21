"""Explicit, pinned download. Never run by application startup."""

import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from docproof.cli import publish
from docproof.recognize import ROOT, checked, metadata


def setup(folder: Path) -> None:
    info = metadata()
    base = f"https://huggingface.co/{info['repository']}/resolve/{info['revision']}/"
    folder.mkdir(exist_ok=True, parents=True)
    for key, spec in info["files"].items():
        dest = folder / key
        if dest.exists():
            checked(dest, spec)
            continue
        with TemporaryDirectory() as d:
            path = Path(d) / key
            subprocess.run(
                [
                    "curl",
                    "-q",
                    "--proto",
                    "=https",
                    "-fsSL",
                    "--max-time",
                    "180",
                    "--max-filesize",
                    str(spec["size"]),
                    base + key,
                    "-o",
                    path,
                ],
                check=True,
            )
            publish(dest, checked(path, spec))


if __name__ == "__main__":
    setup(Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "model")
