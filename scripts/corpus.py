"""Original page fixtures. Render separately authored selections for ink labels."""

import json
import re
import subprocess
import sys
from contextlib import closing
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

import pypdfium2 as pdf
from PIL import Image, ImageChops, ImageDraw
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen.canvas import Canvas

from docproof.layout import bounds
from docproof.math_crops import source_box
from docproof.math_evaluation import intersection

NOTES = (
    "lecture chains oral rational matrix trig probability energy "
    "glossary quadrature switching errata"
).split()
OTHER = "catalogue slides register timetable lab grid poster bulletin".split()
DEV = {
    "lecture",
    "oral",
    "rational",
    "matrix",
    "trig",
    "register",
    "catalogue",
    "timetable",
    "probability",
}


def tex(i: int, proof: int) -> tuple[bytes, list[str]]:
    with TemporaryDirectory() as d:
        result = subprocess.run(
            [
                "pdflatex",
                "-no-shell-escape",
                "-halt-on-error",
                "-output-directory=" + d,
                rf"\def\familyid{{{i}}}\def\proofmode{{{proof}}}\input{{scripts/notes.tex}}",
            ],
            capture_output=True,
            text=True,
            timeout=20,
        )
        if result.returncode:
            raise ValueError(result.stdout[-800:])
        return (Path(d) / "notes.pdf").read_bytes(), re.findall(
            r"^LABEL-(.+)$", result.stdout, re.M
        )


def draw(name: str, mask: bool) -> tuple[bytes, list[str]]:
    stream = BytesIO()
    turn = name == "poster"
    c = Canvas(stream, pagesize=(612, 792), invariant=1)
    if turn:
        c.setPageRotation(90)
        c.setCropBox((0, 0, 720, 560))
    tags: list[str] = []

    def start(tag: str) -> None:
        if mask:
            c.showPage()
        tags.append(tag)

    def text(x: int, y: int, s: str, font: str = "Times-Roman", size: int = 14) -> None:
        c.setFont(font, size)
        c.drawString(x, y, s)

    text(24, 510, name.upper(), "Helvetica-Bold", 18)
    if name in ("timetable", "bulletin"):
        rows = (
            [
                "Rooms C - D",
                "Floors M - P",
                "Pages 16 - 22",
                "Office 415-555-0123",
                "Course CS-205",
                "2026-10-12",
                "Admission $48.90",
                "[7] Bell, 2002",
            ]
            if name == "timetable"
            else [
                "Gates J - K open",
                "April 12, 2026",
                "Vol. 4, pp. 8-16",
                "USD $14.50",
                "Chapter 5 [18]",
                "Revision notes",
                "extension 012-345-6789",
                "Lab ENG-2",
            ]
        )
        for j, s in enumerate(rows):
            if name == "bulletin":
                text(40 + 240 * (j % 2), 440 - 60 * (j // 2), s, "Helvetica")
            else:
                text(40, 465 - 36 * j, s)
        text(
            40,
            160,
            "if a == b: a = b + 2"
            if name == "timetable"
            else "for i in range(5): x += i",
            "Courier",
        )
        text(40, 125, "The letter")
        text(110, 125, "α", "Symbol")
        text(130, 125, "names the first chapter.")
        c.line(40, 318, 130, 318)
        c.line(30, 490, 540, 490)
        c.rect(22, 80, 550, 460)
    elif name in ("register", "grid", "catalogue"):
        terms = {
            "register": [
                "A - B",
                "L - M",
                "d = R - S",
                "k = -0.5",
                "m + n",
                "x / y",
                "u = 8",
                "g(2)",
            ],
            "grid": [
                "a = 1",
                "r = 3",
                "a + r",
                "a - r",
                "ar = 3",
                "b = 6",
                "b / r",
                "b > a",
            ],
            "catalogue": [
                "y = 2",
                "k < 9",
                "w + 1",
                "h = 4",
                "w - h",
                "s > 2",
                "t = 5",
                "s / t",
            ],
        }[name]
        for j, s in enumerate(terms):
            x, y = (
                (85 + 235 * (j % 2), 430 - 80 * (j // 2))
                if name == "grid"
                else (182, 460 - 44 * j)
            )
            if not mask and name != "grid":
                text(40, y, "Evaluate" if name == "register" else "For the bound")
                text(
                    x + int(c.stringWidth(s, "Times-Italic", 14)), y, ", use the chart."
                )
            start("display" if name == "grid" else "inline")
            text(x, y, s, "Times-Italic")
        if name == "grid":
            for x in (38, 268, 498):
                start("table")
                c.line(x, 158, x, 478)
            for y in range(158, 479, 80):
                start("table")
                c.line(38, y, 498, y)
        elif not mask and name == "register":
            text(40, 86, "Sections A - B")

    else:
        x = {"lab": 82, "poster": 8, "slides": 230}[name]
        offset = {"lab": 1, "poster": 4, "slides": 7}[name]
        for i in range(2):
            y = 445 - 54 * i
            start("base")
            text(x, y, "u =" if i == 0 else "v =", "Times-Italic", 18)
            start("part-minus")
            text(x + 34, y, "-", "Times-Roman", 18)
            start("part-decimal")
            text(x + 42, y, f"{offset + i}.5", "Times-Roman", 18)
            start("part-index" if i else "part-exponent")
            text(x + 66, y + (-6 if i else 10), str(i + 2), "Times-Roman", 11)
        if name == "lab":
            x = 350
        start("base")
        text(x, 330, f"({offset} + z", "Times-Italic", 18)
        start("part-closing")
        text(x + 48, 330, ")", "Times-Roman", 18)
        start("base")
        text(x + 16, 276, f"x + {offset}")
        start("part-radical")
        text(x, 276, "√", "Symbol", 18)
        start("part-roof")
        c.line(x + 10, 290, x + 52, 290)
        if name == "lab":
            x = 82
        start("complex")
        text(x + 7, 225, f"a   {offset}")
        text(x + 7, 208, "0   b")
        start("part-brackets")
        for a, dx in [(x, 4), (x + 42, -4)]:
            c.lines([(a, 204, a, 239), (a, 204, a + dx, 204), (a, 239, a + dx, 239)])
        start("complex")
        text(x, 165, f"t = {offset} + 1")
        start("part-continuation")
        text(x + 10, 147, f"= {offset + 1}")
        start("complex")
        text(x + 10, 108, f"x + {offset}")
        text(x + 18, 85, "y")
        start("part-bar")
        c.line(x, 102, x + 56, 102)
        start("image" if name != "slides" else "vector")
        if name == "slides":
            c.lines(
                [
                    (x, 40, x + 10, 52),
                    (x, 52, x + 10, 40),
                    (x + 15, 44, x + 25, 44),
                    (x + 15, 48, x + 25, 48),
                    (x + 30, 40, x + 40, 52),
                    (x + 30, 52, x + 40, 40),
                ]
            )
        else:
            img = Image.new("RGB", (120, 32), "white")
            ImageDraw.Draw(img).text(
                (2, 1), f"q = {offset} + z", fill="black", font_size=22
            )
            c.drawImage(ImageReader(img), x, 35, 90, 24)
    c.save()
    return stream.getvalue(), tags


def build(name: str, root: Path) -> dict[str, Any]:
    if name in NOTES:
        data, tags = tex(NOTES.index(name), 0)
        proof, _ = tex(NOTES.index(name), 1)
    else:
        data, tags = draw(name, False)
        proof, _ = draw(name, True)
    labels: list[dict[str, Any]] = []
    table = []
    with closing(pdf.PdfDocument(proof)) as doc, closing(pdf.PdfDocument(data)) as src:
        assert len(src) == 1 and len(doc) == len(tags) + 1, (name, len(doc), tags)
        with (
            closing(src[0]) as page,
            closing(page.render(scale=2, may_draw_forms=False)) as bm,
        ):
            base = bm.to_pil().convert("RGB")
            mapping = bm.get_posconv(page)
            overlay = ImageDraw.Draw(base)
            for i, tag in enumerate(tags, 1):
                with (
                    closing(doc[i]) as pg,
                    closing(pg.render(scale=2, may_draw_forms=False)) as mask,
                ):
                    gray = mask.to_pil().convert("L")
                    box = ImageChops.invert(gray).getbbox()
                    assert box and gray.size == base.size, (name, tag)
                    region = source_box(mapping, box)
                    overlay.rectangle(
                        box, outline="red" if tag.startswith("part") else "blue"
                    )
                    if tag == "number":
                        labels[-1]["number"] = region
                    elif tag == "table":
                        table.append(region)
                    elif tag.startswith("part"):
                        labels[-1]["critical"][tag[5:]] = region
                        labels[-1]["box"] = bounds([region, labels[-1]["box"]])
                    else:
                        labels.append(
                            dict(
                                id=f"{name}-{len(labels) + 1}",
                                box=region,
                                medium=tag if tag in ("image", "vector") else "text",
                                kind="inline" if tag == "inline" else "display",
                                complex=tag == "complex",
                                critical={},
                                number=None,
                            )
                        )
            base.thumbnail((760, 960))
            base.save(root / f"{name}.png")
    for i, a in enumerate(labels):
        assert all(not intersection(a["box"], b["box"]) for b in labels[:i]), name
    digest = sha256(data).hexdigest()
    (root / f"{name}.pdf").write_bytes(data)
    ann = json.dumps(
        dict(sha256=digest, labels=labels, table=table), sort_keys=True, indent=2
    )
    (root / f"{name}.json").write_text(ann)
    return dict(
        split="dev" if name in DEV else "final",
        sha256=digest,
        family=next(
            (
                f
                for f, g in {
                    "panels": ["slides", "lab", "poster"],
                    "papers": ["chains", "energy"],
                    "prompts": ["catalogue", "register"],
                }.items()
                if name in g
            ),
            name,
        ),
        engine="pdfTeX" if name in NOTES else "ReportLab",
        annotations_sha256=sha256(ann.encode()).hexdigest(),
        count=len(labels),
        inline=sum(a["kind"] == "inline" for a in labels),
        complex=sum(a["complex"] for a in labels),
    )


def generate(folder: Path) -> None:
    folder.mkdir(parents=True)
    manifest = {n: build(n, folder) for n in NOTES + OTHER}
    (folder / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n"
    )


if __name__ == "__main__":
    generate(Path(sys.argv[1]))
