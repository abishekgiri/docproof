"""Reproducible, synthetic PDF sources. Run as python -m scripts.fixtures."""

from contextlib import closing
from io import BytesIO
from pathlib import Path

from PIL import ImageDraw
from reportlab.pdfgen.canvas import Canvas

from docproof.evidence import Box
from docproof.ingestion import ingest
from docproof.rendering import pixel_box

FORMULAS = (
    "E = mc²",
    "x² + y² = z²",
    "a/b = c/d",
    "T(n) = 2T(n/2) + n",
    "f(x) = x³ − 2x + 1",
)
BOXES: tuple[Box, ...] = tuple(
    (68, y - 9, right, y + 23)
    for y, right in zip(range(540, 139, -100), (160, 200, 165, 255, 235), strict=True)
)


def fixture(
    pages: int = 1,
    rotation: int = 0,
    cropped: bool = False,
    blank: bool = False,
    password: str | None = None,
    size: tuple[int, int] = (420, 660),
) -> bytes:
    buf = BytesIO()
    canvas = Canvas(
        buf, pagesize=size, invariant=1, encrypt=password, pageCompression=0
    )
    canvas.setTitle("DocProof | Five reference equations")
    canvas.setAuthor("DocProof synthetic fixtures")
    for index in range(pages):
        canvas.setPageRotation(rotation)
        if cropped:
            canvas.setCropBox((40, 60, 380, 610))
        if not blank:
            canvas.setFillColorRGB(0.08, 0.19, 0.28)
            canvas.setFont("Helvetica-Bold", 12)
            canvas.drawString(72, 580, f"DOCPROOF    /    REFERENCE {index + 1:02}")
            canvas.setFont("Helvetica", 20)
            for formula, box in zip(FORMULAS, BOXES, strict=True):
                canvas.drawString(76, box[1] + 9, formula)
        canvas.showPage()
    canvas.save()
    return buf.getvalue()


def generate(folder: Path) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    files = {
        "math": fixture(),
        "multi": fixture(pages=3),
        "blank": fixture(blank=True),
        "custom": fixture(size=(500, 700)),
        "crop": fixture(cropped=True),
        "protected": fixture(password="fixture-only"),
        "corrupt": b"%PDF-1.7\nbroken\n%%EOF",
        "empty": b"",
        "fake": b"hello",
    }
    for angle in (90, 180, 270):
        files[f"rotate-{angle}"] = fixture(
            rotation=angle,
            cropped=True,
            size=(660, 420) if angle in (90, 270) else (420, 660),
        )
    for name, data in files.items():
        with (folder / f"{name}.pdf").open("xb") as out:
            out.write(data)


def overlay(source: Path, target: Path) -> None:
    with (
        ingest(source) as (doc, _),
        closing(doc[0]) as page,
        closing(page.render(scale=2, may_draw_forms=False)) as bitmap,
        bitmap.to_pil() as image,
    ):
        draw = ImageDraw.Draw(image)
        mapping = bitmap.get_posconv(page)
        for box in BOXES:
            draw.rectangle(
                pixel_box(mapping, box, *image.size), outline="#007F70", width=3
            )
        with target.open("xb") as output:
            image.save(output, format="PNG")


if __name__ == "__main__":
    root = Path("outputs/fixtures")
    generate(root)
    overlay(root / "math.pdf", root / "overlay.png")
    overlay(root / "rotate-90.pdf", root / "rotated-overlay.png")
