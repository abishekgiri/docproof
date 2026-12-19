"""Hand-designed research sheets. Bounds come from the drawing operations."""

import json
from dataclasses import asdict, dataclass
from hashlib import sha256
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageDraw
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase.pdfdoc import PDFStream
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfgen.canvas import Canvas

from docproof.evidence import Box
from docproof.layout import bounds

DEV = (
    "algebra",
    "sentences",
    "pairs",
    "stacks",
    "structures",
    "columns",
    "turn",
    "media",
    "notices",
    "ledger",
)
HELD = ("workbook", "seminar", "appendix", "directory")


@dataclass
class Label:
    id: str
    expression_id: str
    kind: str
    box: Box
    lines: list[str]
    critical: list[Box]
    complexity: str
    medium: str
    equation_number: Box | None
    uncertain: bool = False
    provenance: str = "authored run envelopes v1"


def build(name: str) -> tuple[bytes, list[Label]]:
    buf = BytesIO()
    c = Canvas(
        buf,
        pagesize=(800, 560) if name == "turn" else (560, 800),
        invariant=1,
        pageCompression=0,
    )
    if name == "turn":
        c.setPageRotation(90)
        c.setCropBox((20, 18, 530, 780))
    c.setTitle("DocProof / " + name)
    c.setFillColorRGB(0.07, 0.16, 0.25)
    labels: list[Label] = []

    def run(x: float, y: float, s: str, size: int = 16, font: str = "Helvetica") -> Box:
        c.setFont(font, size)
        c.drawString(x, y, s)
        return x, y - size * 0.20, x + stringWidth(s, font, size), y + size * 0.78

    def mark(
        *parts: Box,
        inline: bool = False,
        complexity: str = "simple",
        medium: str = "text",
        number: Box | None = None,
        rows: int = 1,
        critical: tuple[Box, ...] = (),
    ) -> None:
        ref = f"{name}-{len(labels) + 1:02}"
        labels.append(
            Label(
                "ann-" + ref,
                ref,
                "INLINE" if inline else "DISPLAY",
                bounds(list(parts)),
                [f"{ref}-L{i + 1}" for i in range(rows)],
                list(critical),
                complexity,
                medium,
                number,
            )
        )

    def bar(x: int, y: int, w: int) -> Box:
        c.line(x, y, x + w, y)
        return x, y - 0.5, x + w, y + 0.5

    def fraction(x: int, y: int, a: str, b: str) -> None:
        top = run(x + 8, y + 6, a, 14)
        base = run(x + 8, y - 17, b, 14)
        rule = bar(x, y, int(max(top[2], base[2]) - x) + 8)
        mark(top, base, rule, critical=(top, base, rule), complexity="complex", rows=2)

    def script(x: int, y: int, main: str, small: str, dy: int) -> None:
        base = run(x, y, main, 19)
        index = run(base[2], y + dy, small, 11)
        mark(base, index, critical=(index,))

    def matrix(x: int, y: int, first: str, second: str) -> None:
        a = run(x, y + 9, first, 16, "Courier")
        b = run(x, y - 12, second, 16, "Courier")
        mark(a, b, rows=2, complexity="complex", critical=(a, b))

    def raster(x: int, y: int, value: str) -> None:
        with Image.new("RGB", (360, 80), "white") as im:
            ImageDraw.Draw(im).text((5, 5), value, fill="black", font_size=48)
            a, b, r, t = ImageDraw.Draw(im).textbbox((5, 5), value, font_size=48)
            c.drawImage(ImageReader(im), x, y, 180, 40)
        mark((x + a / 2, y + 40 - t / 2, x + r / 2, y + 40 - b / 2), medium="image")

    def sentence(y: int, pre: str, expr: str, post: str, italic: bool = False) -> None:
        start = run(50, y, pre, 14)[2]
        box = run(start, y, expr, 14, "Times-Italic" if italic else "Helvetica")
        mark(box, inline=True)
        run(box[2], y, post, 14)

    run(44, 748, name.upper() + "   /   STUDY NOTES", 12, "Helvetica-Bold")
    if name == "algebra":
        for i, s in enumerate(
            (
                "E = mc²",
                "x² + y² = z²",
                "a + b = c",
                "f(x) = x³ − 2x + 1",
                "T(n) = 2T(n/2) + n",
                "sin(t) = 0",
                "α + β = π",
                "v ≤ 12",
                "[a + b] / 4",
                "√9 = 3",
            )
        ):
            y = 691 - i * 66
            mark(run(190, y, s, 18), number=run(465, y, f"({i + 1})", 13))
    elif name == "sentences":
        for i, s in enumerate(
            (
                "x",
                "k",
                "p = 7",
                "a/b",
                "u + v",
                "n ≥ 4",
                "log(t)",
                "θ",
                "r²",
                "h(z) = 5",
            )
        ):
            sentence(680 - i * 63, "Let ", s, " denote a quantity.", i in (0, 1, 7))
    elif name == "pairs":
        for i, (a, b) in enumerate(
            (
                ("b = 4", "c = 9"),
                ("u > 2", "v < 8"),
                ("k + 3", "m − 9"),
                ("cos(x)", "tan(y)"),
                ("t = 0", "p ≠ 1"),
            )
        ):
            y = 650 - i * 124
            run(45, y, "Compare")
            mark(run(121, y, a), inline=True)
            run(224, y, "and")
            mark(run(280, y, b), inline=True)
            run(380, y, "here.")
    elif name == "stacks":
        for i, (a, b) in enumerate(
            (("a", "b"), ("3x", "7"), ("k + 1", "k − 1"), ("m", "m + n"))
        ):
            fraction(155, 685 - 70 * i, a, b)
        parts: tuple[Box, ...] = (
            run(169, 404, "u", 12),
            bar(163, 400, 20),
            run(169, 386, "v", 12),
            bar(151, 381, 45),
            run(167, 364, "w", 14),
        )
        mark(*parts, complexity="complex", rows=3, critical=parts)
        for i, (s, t) in enumerate(
            (("z", "5"), ("b", "n"), ("q", "7"), ("M", "ij"), ("λ", "3"))
        ):
            script(170, 315 - i * 58, s, t, 8 if i % 2 == 0 else -5)
    elif name == "structures":
        for i, (op, tail) in enumerate((("∫", "x dx"), ("∑", "k²"), ("∏", "j"))):
            y = 685 - i * 70
            parts = (
                run(158, y, op, 24),
                run(162, y + 22, "n", 10),
                run(162, y - 13, "1", 10),
                run(195, y, tail),
            )
            mark(*parts, critical=parts, complexity="complex", rows=3)
        matrix(140, 475, "[ 1  2 ]", "[ 3  4 ]")
        matrix(140, 405, "{ x   x > 0", "{ 0   x ≤ 0")
        matrix(140, 335, "y = 2x + 3", "  = 2(x + 1) + 1")
        for i, s in enumerate(("lim(t) = 1", "P(A) = 0.5", "g(x) = √x", "r = [2, 5]")):
            mark(run(140, 270 - i * 59, s))
    elif name == "columns":
        for i, s in enumerate(
            (
                "a = 6",
                "b = 8",
                "c = 10",
                "d = 12",
                "e = 14",
                "f = 16",
                "g = 18",
                "h = 20",
                "j = 22",
                "k = 24",
            )
        ):
            x, y = 50 + 260 * (i // 5), 650 - 128 * (i % 5)
            run(x, y + 34, "Observation", 12)
            mark(run(x, y, s, 17))
    elif name == "turn":
        for i, s in enumerate(
            (
                "r + s = t",
                "m² = 49",
                "tanh(z)",
                "p < q",
                "n! = 6",
                "πr²",
                "u − v = 0",
                "s = vt",
                "x ≠ y",
                "F = ma",
            )
        ):
            mark(run(65, 680 - i * 65, s, 20, "Times-Roman"))
    elif name == "media":
        for i, s in enumerate(("x + 8 = 15", "P = IV", "6 + 7 = 13")):
            raster(100, 660 - i * 65, s)
        # Vector-only 1 + 1 = 2.
        for x in (90, 150):
            c.line(x, 460, x, 484)
        c.line(110, 472, 130, 472)
        c.line(120, 462, 120, 482)
        c.line(165, 468, 185, 468)
        c.line(165, 476, 185, 476)
        c.lines([(200, 484, 219, 484), (219, 484, 200, 460), (200, 460, 220, 460)])
        mark((89, 459, 221, 485), medium="vector")
        for i, s in enumerate(
            ("ω = 8", "R = V / I", "D = 2r", "v = 5 m/s", "w + 8", "A = bh")
        ):
            mark(run(80, 390 - i * 60, s))
    elif name == "notices":
        for i, s in enumerate(
            (
                "Meeting: 2026-12-19",
                "Call 316-555-0142",
                "Balance −$45.20",
                "Team α won 14% of votes.",
                "• Bring a notebook.",
                "Smith [3], pp. 4-9.",
                "Page 17",
                "Underlined caption",
                "See the next paragraph.",
            )
        ):
            run(40, 675 - i * 68, s)
        bar(40, 195, 150)
        bar(40, 725, 460)
    elif name == "ledger":
        for i, s in enumerate(
            ("for i in range(10):", "    count += i", "if a == b:", "    x = y + 1")
        ):
            run(40, 680 - i * 35, s, 15, "Courier")
        for i in range(5):
            run(65, 410 - 60 * i, str(100 + i))
            run(300, 410 - 60 * i, f"${22 + i}.50")
            bar(40, 400 - 60 * i, 390)
    elif name == "workbook":
        for i, s in enumerate(
            (
                "L = 2πr",
                "x − 1 > 0",
                "A(t)",
                "η",
                "n / 8",
                "B = 3a",
                "sin(φ)",
                "C = 10",
                "z³",
                "s + 1 = 9",
            )
        ):
            y = 698 - i * 67
            run(42, y, f"{i + 1}.", 12)
            pre = run(76, y, "Evaluate ", 15, "Times-Roman")
            item = run(pre[2], y, s, 15, "Times-Italic")
            run(item[2], y, ", then justify the result.", 15, "Times-Roman")
            mark(item, inline=True)
    elif name == "seminar":
        for i, s in enumerate(("H = U + PV", "Δ = b² − 4ac", "p(t) = t / 3", "y ≥ 17")):
            y = 700 - 74 * i
            run(45, y, "Example", 11)
            mark(run(235, y, s, 19), number=run(480, y, f"({20 + i})"))
        fraction(230, 385, "a − b", "2c")
        matrix(210, 300, "[ 0  1 ]", "[ 1  0 ]")
        script(225, 215, "Q", "max", -5)
        script(320, 215, "t", "6", 8)
        sentence(145, "Assume ", "d = 5", ", with fixed radius.")
        raster(215, 50, "u = 31")
    elif name == "appendix":
        # Deliberately break the mapping for the visible capital Z.
        doc = vars(c)["_doc"]
        doc.idToObject["F1"].ToUnicode = doc.Reference(
            PDFStream(
                content=b"""begincmap
1 begincodespacerange
<00> <FF>
endcodespacerange
1 beginbfchar
<5A> <0000>
endbfchar
endcmap"""
            )
        )
        for i, s in enumerate(
            (
                "Z = 23",
                "X = 2",
                "a > 0",
                "1 / q",
                "log(n)",
                "j + k",
                "N = 15",
                "F(t)",
                "b ≠ c",
                "8 − a",
            )
        ):
            y = 673 - i * 58
            run(60, y, "Constraint", 13, "Times-Roman")
            mark(run(305, y, s), medium="broken" if not i else "text")
            bar(40, y - 18, 460)
        c.line(250, 130, 250, 705)
    elif name == "directory":
        for i, s in enumerate(
            (
                "Publication dates",
                "2025/08/30",
                "New York, NY 10001",
                "Office: +1 212 555 0101",
                "[42] Adams (1998)",
                "Profit + 15%",
                "Rooms A - B",
                "See chapter 2.",
                "4. Conclusions",
            )
        ):
            run(90, 685 - i * 60, s, 18, "Times-Roman")
    else:
        raise ValueError(name)
    c.showPage()
    c.save()
    return buf.getvalue(), labels


def generate(root: Path) -> None:
    root.mkdir(parents=True, exist_ok=False)
    manifest = {}
    for name in DEV + HELD:
        data, labels = build(name)
        digest = sha256(data).hexdigest()
        (root / f"{name}.pdf").write_bytes(data)
        record = dict(
            schema="1.0",
            document_id=name,
            sha256=digest,
            page_index=0,
            page_number=1,
            coordinates="PDF lbrt",
            annotations=[asdict(a) for a in labels],
        )
        encoded = json.dumps(record, sort_keys=True, indent=2).encode()
        (root / f"{name}.json").write_bytes(encoded)
        manifest[name] = dict(
            split="dev" if name in DEV else "held",
            sha256=digest,
            annotations_sha256=sha256(encoded).hexdigest(),
            count=len(labels),
        )
    (root / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n"
    )


if __name__ == "__main__":
    generate(Path("outputs/math-v1"))
