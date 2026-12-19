"""Synthetic layouts and independent transcription targets, without PDFium calls."""

from dataclasses import dataclass
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageDraw
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase.pdfdoc import PDFStream
from reportlab.pdfgen.canvas import Canvas

from scripts.fixtures import fixture


@dataclass(frozen=True)
class Reference:
    blocks: tuple[str, ...] = ()
    kind: str = "TEXT_DOMINANT"
    prose: bool = False


MATH = (
    "DOCPROOF / REFERENCE 01",
    "E = mc²",
    "x² + y² = z²",
    "a/b = c/d",
    "T(n) = 2T(n/2) + n",
    "f(x) = x³ − 2x + 1",
)
CASES = {
    "simple": Reference(("A short digital line.",), prose=True),
    "paragraphs": Reference(
        (
            "Field notes",
            "One quiet morning.\nWe measured the tide.",
            "Later the water fell.",
        ),
        prose=True,
    ),
    "columns": Reference(
        (
            "RESEARCH NOTES",
            "Two observations across the estuary",
            "First sample\nLow tide",
            "Second sample\nHigh tide",
            "Page 1",
        ),
        prose=True,
    ),
    "unicode": Reference(("Café naïve α β − 3",)),
    "mapping": Reference(("ﬁe\u0301𝐀D",)),
    "scripts": Reference(
        (
            "Take x2 and ai",
            "a\nb",
            "Then x + y = 3.",
        )
    ),
    "vertical": Reference(("Turn",)),
    "hidden": Reference(("Visible",), "UNCERTAIN"),
    "image": Reference((), "IMAGE_ONLY_CANDIDATE"),
    "mixed": Reference(("A caption",), "MIXED_CONTENT"),
    "vector": Reference((), "GRAPHICS_ONLY_CANDIDATE"),
    "blank": Reference((), "BLANK_CANDIDATE"),
    "math": Reference(MATH),
    "crop": Reference(MATH),
    **{f"rotate-{a}": Reference(MATH) for a in (90, 180, 270)},
}

# Independent physical regions for the five column blocks, in reference order.
REGIONS = (
    (32, 292, 180, 316),
    (32, 244, 464, 278),
    (32, 153, 210, 207),
    (262, 153, 453, 207),
    (32, 16, 130, 43),
)


def build(name: str) -> bytes:
    if name in ("math", "crop", "blank"):
        return fixture(cropped=name == "crop", blank=name == "blank")
    if name.startswith("rotate-"):
        angle = int(name.split("-")[1])
        return fixture(
            rotation=angle,
            cropped=True,
            size=(420, 660) if angle == 180 else (660, 420),
        )
    buf = BytesIO()
    c = Canvas(buf, pagesize=(480, 340), invariant=1, pageCompression=0)
    c.setFillColorRGB(0.08, 0.18, 0.28)
    c.setFont("Helvetica", 16)
    if name == "simple":
        c.drawString(40, 210, "A short digital line.")
    elif name == "paragraphs":
        c.setFont("Helvetica-Bold", 23)
        c.drawString(40, 270, "Field notes")
        c.setFont("Helvetica", 16)
        c.drawString(40, 210, "One quiet morning.")
        c.drawString(40, 190, "We measured the tide.")
        c.setFont("Helvetica-Oblique", 16)
        c.drawString(40, 130, "Later the water fell.")
    elif name == "columns":
        c.setFont("Helvetica-Bold", 11)
        c.drawString(40, 300, "RESEARCH NOTES")
        c.setFont("Helvetica-Bold", 21)
        c.drawString(40, 250, "Two observations across the estuary")
        c.setFont("Helvetica", 16)
        c.drawString(270, 190, "Second sample")
        c.drawString(270, 170, "High tide")
        c.drawString(40, 190, "First sample")
        c.drawString(40, 170, "Low tide")
        c.setFont("Helvetica", 11)
        c.drawString(40, 25, "Page 1")
    elif name == "unicode":
        c.drawString(40, 210, "Café naïve α β − 3")
    elif name == "mapping":
        # Adversarial encoding test. Visible ABCD deliberately differs from metadata.
        stream = PDFStream(
            content=b"""begincmap
1 begincodespacerange
<00> <FF>
endcodespacerange
4 beginbfchar
<41> <fb01>
<42> <00650301>
<43> <D835DC00>
<44> <0000>
endbfchar
endcmap"""
        )
        document = vars(c)["_doc"]
        document.idToObject["F1"].ToUnicode = document.Reference(stream)
        c.drawString(40, 210, "ABCD")
    elif name == "scripts":
        c.setFont("Helvetica", 20)
        c.drawString(40, 245, "Take x")
        c.setFont("Helvetica", 12)
        c.drawString(101, 253, "2")
        c.setFont("Helvetica", 20)
        c.drawString(114, 245, "and a")
        c.setFont("Helvetica", 12)
        c.drawString(165, 240, "i")
        c.setFont("Helvetica", 16)
        c.drawString(218, 177, "a")
        c.line(208, 172, 237, 172)
        c.drawString(218, 154, "b")
        c.drawString(40, 75, "Then x + y = 3.")
    elif name == "vertical":
        c.translate(150, 95)
        c.rotate(90)
        c.drawString(0, 0, "Turn")
    elif name == "hidden":
        c.drawString(40, 180, "Visible")
        c.drawString(40, 180, "Shadow", mode=3)
    elif name in ("image", "mixed"):
        with Image.new("RGB", (600, 150), "#edf5f9") as im:
            ImageDraw.Draw(im).text(
                (40, 40), "Raster text", font_size=48, fill="#102338"
            )
            c.drawImage(ImageReader(im), 40, 140, 400, 100)
        if name == "mixed":
            c.drawString(40, 90, "A caption")
    elif name == "vector":
        c.circle(140, 150, 70)
    else:
        raise ValueError(name)
    c.showPage()
    c.save()
    return buf.getvalue()


def generate(folder: Path) -> None:
    folder.mkdir(parents=True, exist_ok=False)
    for name in CASES:
        (folder / f"{name}.pdf").write_bytes(build(name))


if __name__ == "__main__":
    generate(Path("outputs/text-cases"))
