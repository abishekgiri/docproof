"""Replay the three local detectors on identical frozen pages."""

import json
import resource
import subprocess
import sys
import time
from pathlib import Path

from scripts.external_eval import ROOT, dataset

OUT = Path("outputs/phase6a1")


def execute() -> None:
    target = OUT / "detectors"
    target.mkdir()
    timings = []
    for page in dataset()["pages"]:
        key = page["id"]
        for name in ("baseline", "combined", "combined-v2"):
            dest = target / (key + "-" + name)
            dest.mkdir()
            begin = time.perf_counter()
            subprocess.run(
                [
                    Path(sys.executable).with_name("docproof"),
                    "localize",
                    ROOT / "pages" / (key + ".pdf"),
                    "--page",
                    "1",
                    "--output",
                    dest / "loc.json",
                    "--crops-dir",
                    dest / "crops",
                    "--detector",
                    name,
                    *(["--adaptive"] if name != "baseline" else []),
                ],
                timeout=60,
                check=True,
            )
            timings.append(
                dict(
                    page=key,
                    name=name,
                    seconds=time.perf_counter() - begin,
                    children_peak_bytes=resource.getrusage(
                        resource.RUSAGE_CHILDREN
                    ).ru_maxrss,
                )
            )
    (target / "times.json").write_text(json.dumps(timings))


if __name__ == "__main__":
    execute()
