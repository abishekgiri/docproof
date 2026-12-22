"""Phase 6A. Pinned inputs only. No reference text in inference or verification."""

import subprocess
import sys
from pathlib import Path

from PIL import Image

from docproof.math_evidence import encode
from docproof.recognize import SUCCESS, Local
from docproof.review_export import export
from docproof.review_store import obj, prepare
from docproof.source_region import Record, bind, crop_bytes, digest, require
from docproof.verify import run
from scripts.review_demo import put

ROOT = Path("outputs/phase6a")
SYSTEM = Path("docs/research/phase6-system.sha256")
DATA = Path("docs/research/phase6-independent-dataset-manifest.json")
PIN = "2938b2f819cddbb6e44294cdc144328e1127bbde809cac10de6c4e3cc9853c77"


def check(p: Path, sha: str) -> None:
    require(digest(p.read_bytes()) == sha, "Input changed")


def dataset() -> Record:
    check(DATA, PIN)
    d = obj(DATA.read_bytes())
    check(SYSTEM, d["system"])
    for line in SYSTEM.read_text().splitlines():
        h, f = line.split("  ")
        check(Path(f), h)
    for a in d["pages"]:
        k = a["id"]
        check(ROOT / "originals" / (k.split("-")[0] + ".pdf"), a["source"])
        check(ROOT / "pages" / (k + ".pdf"), a["pdf"])
    return d


def process(page: Record, out: Path, model: Local) -> None:
    out.mkdir()
    source = ROOT / "pages" / (page["id"] + ".pdf")
    cli = Path(sys.executable).with_name("docproof")
    for cmd, args in [
        ("render", ["--dpi", "144", "--output", str(out / "page.png")]),
        (
            "localize",
            [
                "--output",
                str(out / "loc.json"),
                "--crops-dir",
                str(out / "auto"),
                "--detector",
                "combined-v2",
                "--adaptive",
            ],
        ),
    ]:
        r = subprocess.run(
            [cli, cmd, source, "--page", "1", *args], capture_output=True, timeout=50
        )
        if r.returncode:
            (out / (cmd + ".error")).write_bytes(r.stderr)
    plan = out / "plan"
    plan.mkdir()
    items = []
    loc = out / "loc.json"
    candidates = obj(loc.read_bytes())["pages"][0]["candidates"] if loc.exists() else []
    for arm, rows in [("B", candidates), ("A", page["regions"])]:
        for row in rows:
            key = arm + str(row["id"])
            folder = out / key
            folder.mkdir()
            crop = folder / "crop.png"
            if arm == "A":
                rect = row["pixels"]
                with Image.open(out / "page.png") as im:
                    crop.write_bytes(crop_bytes(im, tuple(rect), 4))
                status = "READY_FOR_RECOGNITION"
            else:
                spec = row["crop"]
                rect = spec["pixels"]
                status = spec["status"]
                crop.write_bytes((out / "auto" / spec["filename"]).read_bytes())
                check(crop, spec["sha256"])
            result = model.run(crop)
            (folder / "ocr.json").write_bytes(encode(result))
            raw = result["raw"] if result["status"] == SUCCESS else ""
            receipt = bind(
                page["pdf"],
                1,
                tuple(rect),
                digest(crop.read_bytes()),
                raw,
                status,
                4 if arm == "A" else 0,
            )
            path = folder / "receipt.json"
            path.write_bytes(encode(receipt))
            pin = digest(encode(receipt))
            report, times = run(source, path, crop, pin)
            (folder / "report.json").write_bytes(encode(report))
            (folder / "time.json").write_bytes(encode(times))
            if arm == "B":
                items.append(
                    put(
                        plan,
                        key,
                        row["kind"].lower(),
                        receipt,
                        crop.read_bytes(),
                        encode(report),
                    )
                )
    index = dict(
        items=items,
        schema="plan-1",
        document=page["pdf"],
        title="External sample " + page["id"],
        origin=page["credit"],
        gaps=[
            "Order and placement uncertain. Check mixed lines on page.",
            "Figures, tables, paths and undetected mathematics require page review.",
        ],
    )
    (plan / "index.json").write_bytes(encode(index))
    try:
        prepare(source, plan, out / "draft", True)
        export(out / "draft" / "manifest.json", "draft", out / "partial.html")
    except (ValueError, OSError, KeyError) as exc:
        (out / "export.error").write_text(str(exc)[:120])
    print(page["id"], len(candidates), len(page["regions"]), flush=True)


def execute(out: Path) -> None:
    data = dataset()
    out.mkdir()
    model = Local(Path("outputs/recognition/clean/bin/python"))
    try:
        for page in data["pages"]:
            process(page, out / page["id"], model)
    finally:
        model.close()


if __name__ == "__main__":
    execute(Path(sys.argv[1]))
