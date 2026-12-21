"""Selected authored labels. No prediction goes into a reference image."""

import json
import sys
from contextlib import closing
from hashlib import sha256
from pathlib import Path

import pypdfium2 as pdf
from PIL import Image, ImageDraw, ImageOps

from docproof.ingestion import ingest
from docproof.recognize import Record
from docproof.rendering import pixel_box
from scripts.assignment import assign
from scripts.corpus import draw as render_panel
from scripts.evaluate_math import contains

CASES = {
    "algebra": {
        "lecture-2": "h>0",
        "register-1": "A-B",
        "glossary-11": "v",
        "grid-4": "a-r",
        "probability-1": "p=0.4",
        "trig-1": r"p=\cos(t)",
    },
    "script": {
        "lecture-5": "v=3x^{2}-4x+1",
        "chains-1": "u_i",
        "errata-4": "b_{j}=b_{j-1}+2",
        "lab-1": "u=-1.5^{2}",
    },
    "fraction": {
        "lecture-6": r"\frac{f(x+h)-f(x)}{h}",
        "rational-1": r"\frac{1}{1+\frac{2}{x+3}}",
        "rational-2": r"\frac{\frac{a}{b}}{c+d}",
        "quadrature-4": r"\frac{f(x_1)-f(x_0)}{x_1-x_0}",
    },
    "operator": {
        "energy-3": r"\int_{-1}^{1} u(x)^2\,dx",
        "chains-7": r"\prod_{j=1}^{n}(1+q w_j)",
        "quadrature-7": r"\sum_{j=0}^{4} h f(jh)",
        "trig-6": r"\int_0^{2\pi}\cos^2(t)\,dt",
    },
    "radical": {
        "lab-4": r"\sqrt{x+1}",
        "rational-3": r"\frac{x^2+1}{\sqrt{1+x^4}}",
        "quadrature-6": r"\int_{x_0}^{x_1}\sqrt{4-y^2}\,dy",
    },
    "structure": {
        "switching-2": r"\begin{bmatrix}1&-2&4\\0&3&5\end{bmatrix}",
        "matrix-3": r"g(x)=\begin{cases}2x&x<0\\x^2&x\ge0\end{cases}",
        "switching-3": r"\begin{aligned}z&=F(2)+F(0)\\&=4+0\\&=4\end{aligned}",
    },
}


def prepare(root: Path, dev: Path, final: Path, out: Path) -> None:
    out.mkdir(parents=True)
    split = json.loads(Path("docs/research/math-split-v2.json").read_bytes())
    sheet = Image.new("RGB", (1140, 12 * 125), "#e7eef4")
    draw = ImageDraw.Draw(sheet)
    rows: list[Record] = []
    for category, group in CASES.items():
        for key, ref in group.items():
            name, num = key.split("-")
            spec = split[name]
            run = dev if spec["split"] == "dev" else final
            annotations = (root / (name + ".json")).read_bytes()
            assert sha256(annotations).hexdigest() == spec["annotations_sha256"]
            labels = json.loads(annotations)["labels"]
            label = labels[int(num) - 1]
            assert key == label["id"]
            source = root / (name + ".pdf")
            with (
                ingest(source) as (doc, info),
                closing(doc[0]) as pg,
                closing(pg.render(scale=2, may_draw_forms=False)) as bm,
            ):
                assert info.sha256 == spec["sha256"]
                rect = pixel_box(bm.get_posconv(pg), label["box"], bm.width, bm.height)
                image = ImageOps.expand(
                    bm.to_pil().convert("RGB").crop(rect), 4, fill="white"
                )
            # The italic B overlaps the following comma's bounding rectangle.
            if key == "register-1":
                with (
                    closing(pdf.PdfDocument(render_panel(name, True)[0])) as mask,
                    closing(mask[1]) as pg,
                    closing(pg.render(scale=2, may_draw_forms=False)) as bm,
                ):
                    image = ImageOps.expand(
                        bm.to_pil().convert("RGB").crop(rect), 4, fill="white"
                    )
            path = out / (key + "-A.png")
            image.save(path, dpi=(144, 144))
            d = json.loads((run / "D" / (name + ".json")).read_bytes())
            assert d["document"]["sha256"] == info.sha256
            items = d["pages"][0]["candidates"]
            matches = assign([c["box"] for c in items], [a["box"] for a in labels], 0.5)
            j = next((i for i, k in matches.items() if k == int(num) - 1), None)
            auto = None
            x, y = (len(rows) % 2) * 570, (len(rows) // 2) * 125
            draw.text((x + 10, y + 5), key + "    " + ref, fill="black", font_size=14)
            sheet.paste(image, (x + 10, y + 32))
            if j is not None:
                c = items[j]
                crop = c["crop"]
                b = (run / "D" / name / crop["filename"]).read_bytes()
                assert sha256(b).hexdigest() == crop["sha256"]
                other = out / (key + "-B.png")
                other.write_bytes(b)
                with Image.open(other) as img:
                    sheet.paste(img, (x + 282, y + 32))
                auto = dict(
                    path=other.name,
                    id=c["id"],
                    box=c["box"],
                    warnings=c["warnings"],
                    crop=crop,
                    complete=contains(crop["pdf_box"], label["box"]),
                )
            else:
                draw.text((x + 282, y + 44), "No match", fill="maroon")
            rows.append(
                dict(
                    id=key,
                    document=name,
                    sha256=info.sha256,
                    page=1,
                    page_index=0,
                    annotation_hash=spec["annotations_sha256"],
                    label=label,
                    category=category,
                    latex=ref,
                    provenance="scripts/notes.tex"
                    if spec["engine"] == "pdfTeX"
                    else "scripts/corpus.py manual",
                    uncertainty="script grouping inferred"
                    if key == "lab-1"
                    else "single annotator",
                    review="agent visual review, human pending",
                    reference=dict(
                        path=path.name,
                        pixels=rect,
                        white_border=4,
                        isolated_mask=key == "register-1",
                        sha256=sha256(path.read_bytes()).hexdigest(),
                    ),
                    automatic=auto,
                )
            )
    sheet.save(out / "review.png")
    (out / "manifest.json").write_text(
        json.dumps(rows, sort_keys=True, indent=2) + "\n"
    )


if __name__ == "__main__":
    prepare(*(Path(a) for a in sys.argv[1:]))
