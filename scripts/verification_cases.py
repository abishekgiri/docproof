"""Trusted, authored PDF production and receipt adapter, separate from decisions."""

import json
import sys
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageDraw
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen.canvas import Canvas

from docproof.math_evidence import encode
from docproof.recognize import Local
from docproof.source_region import (
    MODEL,
    REVISION,
    Record,
    Rect,
    Region,
    bind,
    capture,
    digest,
)

DOC = Path("docs/research")


def draw(item: Record) -> tuple[bytes, Rect]:
    buf = BytesIO()
    c = Canvas(buf, pagesize=(320, 140), invariant=1)
    font = ["Times-Roman", "Helvetica", "Courier"][sum(map(ord, item["family"])) % 3]
    kind, s = item["kind"], item["layout"]

    def text(x: float, y: float, value: str, size: int = 18) -> None:
        c.setFont(font, size)
        c.drawString(x, y, value)

    if item["inline"]:
        text(6, 60, "Given", 12)
        text(230, 60, "find the result.", 12)
    if kind == "script":
        text(80, 60, s[0])
        text(94, 69 if s[1] == "^" else 54, s[2], 11)
    elif kind == "frac":
        a, b = s.split("/")
        text(85, 80, a)
        text(85, 48, b)
        c.setLineWidth(1)
        c.line(80, 71, 130, 71)
    elif kind in ("matrix", "rows"):
        for i, row in enumerate(s.split("|")):
            if kind == "rows":
                text(80, 80 - 28 * i, row)
            else:
                for j, ch in enumerate(row):
                    text(80 + 30 * j, 80 - 28 * i, ch)
    elif kind in ("sum", "integral"):
        low, high, body = s.split("|")
        text(80, 60, "∑" if kind == "sum" else "∫", 24)
        text(82, 44, low, 11)
        text(85, 86, high, 11)
        text(110, 60, body)
    elif kind in ("root", "cube"):
        text(80, 60, "√", 24)
        text(96, 60, s)
        c.line(95, 77, 135, 77)
        if kind == "cube":
            text(74, 75, "3", 10)
    elif kind == "raster":
        image = Image.new("RGB", (150, 60), "white")
        ImageDraw.Draw(image).text((5, 5), s, fill="black", font_size=32)
        c.drawImage(ImageReader(image), 80, 54, 75, 30)
    elif kind == "vector":
        text(80, 60, "M")
        c.line(98, 66, 108, 66)
        text(111, 60, "N")
    else:
        text(80, 60, s)
        if kind == "hidden":
            t = c.beginText(80, 60)
            t.setTextRenderMode(3)
            t.textOut("D")
            c.drawText(t)
        if kind == "duplicate":
            text(80, 60, s)
    c.save()
    return buf.getvalue(), (130, 70, 204 if kind == "clipped" else 360, 220)


def generate(out: Path, root: Path, pilot: Path, fresh: bool = False) -> None:
    out.mkdir(parents=True)
    archive = json.loads((DOC / "phase2b-results.json").read_bytes())
    labels: Record = {}
    jobs: Record = {}
    review: Record = {}
    model = Local()
    predictions: Record = (
        {} if fresh else json.loads((DOC / "verification-ocr.json").read_bytes())
    )

    def add(pdf: bytes, crop: bytes, receipt: Record, label: Record) -> None:
        tag = digest(encode(receipt) + str(len(jobs)).encode())[:16]
        folder = out / tag
        folder.mkdir()
        (folder / "source.pdf").write_bytes(pdf)
        (folder / "crop.png").write_bytes(crop)
        (folder / "receipt.json").write_bytes(encode(receipt))
        jobs[tag] = digest(encode(receipt))
        labels[tag] = label
        review[tag] = dict(
            crop=tag + "/crop.png", candidate=receipt["recognition"]["raw"]
        )

    manifest = json.loads((DOC / "verification-dataset-manifest.json").read_bytes())
    for i, item in enumerate(manifest):
        pdf, rect = draw(item)
        path = out / f"{digest(pdf)}.pdf"
        path.write_bytes(pdf)
        parts: list[bytes] = []

        def save(
            document: str, data: bytes, region: Region, parts: list[bytes] = parts
        ) -> None:
            parts.append(data)

        capture(path, 1, rect, 0, "READY_FOR_RECOGNITION", save)
        crop = parts[0]
        key = digest(crop)
        if fresh:
            png = out / f"{key}.png"
            png.write_bytes(crop)
            r = model.run(png)
            assert r["input_sha256"] == key and r["status"] == "RECOGNIZED_UNVERIFIED"
            predictions[key] = dict(
                raw=r["raw"],
                token_ids=r["token_ids"],
                revision=REVISION,
                warnings=r["warnings"],
                status=r["status"],
            )
        assert predictions[key]["revision"] == REVISION
        choices = [
            ("control", item["reference"]),
            ("format", item["formatting"]),
            *(("mutation", s) for s in item["mutations"]),
            ("ocr", predictions[key]["raw"]),
        ]
        for group, raw in choices:
            label = dict(
                family=item["family"],
                split=item["split"],
                source=i,
                group=group,
                supported=item["supported"],
                kind=item["kind"],
                correct=group != "mutation"
                if group != "ocr"
                else predictions[key].get("correct"),
            )
            origin = (MODEL, REVISION) if group == "ocr" else ("manual", "1")
            quality = "READY_FOR_RECOGNITION"
            add(
                pdf,
                crop,
                bind(digest(pdf), 1, rect, key, raw, quality, 0, *origin),
                label,
            )
    model.close()
    if fresh:
        (out / "ocr.json").write_bytes(encode(predictions))
    specs = {
        a["id"]: a
        for a in json.loads((DOC / "recognition-dataset-manifest.json").read_bytes())
    }
    assert archive["model"]["revision"] == REVISION
    for row in archive["rows"]:
        if "raw" not in row:
            continue
        a = specs[row["id"]]
        oracle = row["condition"] == "A"
        loc = row["source"]
        spec = loc if oracle else loc["crop"]
        pdf = (root / (a["document"] + ".pdf")).read_bytes()
        crop = (pilot / loc["path"]).read_bytes()
        assert digest(pdf) == row["source_sha256"] == a["sha256"]
        assert digest(crop) == row["input_sha256"] == spec["sha256"]
        assert row["status"] == "RECOGNIZED_UNVERIFIED"
        quality = (
            "MASKED"
            if spec.get("isolated_mask")
            else spec.get("status", "READY_FOR_RECOGNITION")
        )
        receipt = bind(
            digest(pdf),
            a["page"],
            spec["pixels"],
            digest(crop),
            row["raw"],
            quality,
            spec.get("white_border", 0),
        )
        add(
            pdf,
            crop,
            receipt,
            dict(
                split="dev",
                family=a["document"],
                source=a["id"],
                group=row["condition"],
                correct=row["review"]["faithful"],
                kind=a["category"],
                supported=False,
            ),
        )
    for name, obj in (("jobs", jobs), ("labels", labels), ("blind", review)):
        (out / (name + ".json")).write_bytes(encode(obj))


if __name__ == "__main__":
    generate(
        Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), "--fresh" in sys.argv
    )
