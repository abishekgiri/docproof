import json
import subprocess
import sys
from contextlib import closing
from hashlib import sha256
from io import BytesIO
from pathlib import Path

import pypdfium2 as pdf
import pytest
from PIL import Image

from docproof.evidence import ProcessingError, RenderConfig
from docproof.extraction import encode, extract
from docproof.ingestion import ingest
from docproof.rendering import pixel_box
from docproof.text_models import PageText
from scripts.evaluate_text import distance
from scripts.fixtures import fixture
from scripts.text_cases import CASES, build, generate


@pytest.fixture(scope="module")
def cases(tmp_path_factory: pytest.TempPathFactory) -> Path:
    root = tmp_path_factory.mktemp("text") / "sources"
    generate(root)
    return root


def read(root: Path, name: str) -> PageText:
    with ingest(root / f"{name}.pdf") as pair:
        result, _ = extract(*pair)
        return result.pages[0]


def test_references_and_reproduction(cases: Path) -> None:
    for name, ref in CASES.items():
        assert (cases / f"{name}.pdf").read_bytes() == build(name)
        p = read(cases, name)
        assert p.content.classification == ref.kind, name
        for block in p.blocks:
            assert block.page_number == p.page.number and block.line_ids
            assert all(0 <= i < len(p.characters) for i in block.indices)
    assert distance("kitten", "sitting") == 3
    assert distance(["alpha", "beta"], ["beta"]) == 1


def test_text_and_generated_breaks(cases: Path) -> None:
    p = read(cases, "paragraphs")
    assert p.raw_text == "\r\n".join(CASES["paragraphs"].blocks).replace(
        "morning.\n", "morning.\r\n"
    )
    assert [b.text for b in p.blocks] == list(CASES["paragraphs"].blocks)
    assert len(p.lines) == 4
    assert {c.size for c in p.characters} == {None, 16, 23}
    assert {"Helvetica-Bold", "Helvetica-Oblique"} <= {c.font for c in p.characters}
    breaks = [c for c in p.characters if c.generated]
    assert [c.char for c in breaks] == ["\r", "\n"] * 3
    assert all(c.box is None and "no_ink_box" in c.warnings for c in breaks)
    assert all(c.index == c.text_index for c in p.characters)


def test_unicode_and_unreliable_map(cases: Path) -> None:
    p = read(cases, "unicode")
    assert p.raw_text == p.bounded_text == "Café naïve α β − 3"
    mapped = read(cases, "mapping")
    assert mapped.bounded_text == "fie\u0301𝐀"
    assert mapped.raw_text.endswith("\ufffe")
    assert len(mapped.raw_text) == 6 and len(mapped.characters) == 7
    assert [c.unicode_value for c in mapped.characters[-3:]] == [0xD835, 0xDC00, None]
    assert mapped.characters[-1].text_index == 6
    assert mapped.characters[-1].char is None
    assert "incomplete_mapping" in mapped.warnings
    assert "bounded_text_differs" in mapped.warnings


def test_displaced_characters(cases: Path) -> None:
    p = read(cases, "scripts")
    assert p.lines[0].text == "Take x2 and ai"
    assert any(c.generated and c.char == " " for c in p.characters)
    assert p.characters[6].origin == pytest.approx((101, 253))
    assert p.characters[13].origin == pytest.approx((165, 240))
    assert p.characters[5].size == 20 and p.characters[6].size == 12
    assert p.content.vectors == 1


def test_column_order(cases: Path) -> None:
    p = read(cases, "columns")
    assert p.raw_text.index("Second") < p.raw_text.index("First")
    assert [b.text for b in p.blocks] == list(CASES["columns"].blocks)
    assert p.inferred_order == [f"p1-b{i}" for i in (1, 2, 3, 4, 5)]
    assert p.extraction_order == [f"p1-b{i}" for i in (1, 2, 4, 3, 5)]
    assert p.characters[0].origin == (40, 300)


def test_visibility_and_objects(cases: Path) -> None:
    assert read(cases, "image").content.image_box_area_ratio > 0
    assert read(cases, "mixed").raw_text == "A caption"
    assert read(cases, "vector").content.vectors == 1
    assert read(cases, "blank").characters == []
    hidden = read(cases, "hidden")
    assert "Shadow" in hidden.raw_text and hidden.blocks[0].text == "Visible"
    assert any(c.render_mode == 3 for c in hidden.characters)
    vertical = read(cases, "vertical")
    assert vertical.raw_text == "Turn" and not vertical.lines
    assert "unsupported_orientation" in vertical.warnings


@pytest.mark.parametrize("angle", [0, 90, 180, 270])
def test_character_overlay(cases: Path, angle: int) -> None:
    name = f"rotate-{angle}" if angle else "crop"
    with ingest(cases / f"{name}.pdf") as (doc, info):
        result, png = extract(doc, info, 1, RenderConfig())
        assert result.overlay and result.overlay.png_sha256 == sha256(png).hexdigest()
        p = result.pages[0]
        assert p.page.rotation_clockwise == angle
        box = next(c.box for c in p.characters if c.char == "E" and c.size == 20)
        assert box and box == pytest.approx((77.58, 540, 88.26, 554.32), abs=0.01)
        with (
            closing(doc[0]) as page,
            closing(page.render(2, may_draw_forms=False)) as bm,
        ):
            x, y, r, b = pixel_box(bm.get_posconv(page), box, bm.width, bm.height)
            with Image.open(BytesIO(png)) as im:
                pixel = im.getpixel((x, y))
                assert isinstance(pixel, tuple) and pixel[:3] == (57, 151, 189)
                assert 0 <= x < r <= im.width and 0 <= y < b <= im.height


def test_multipage_and_limits(tmp_path: Path) -> None:
    path = tmp_path / "multi.pdf"
    path.write_bytes(fixture(pages=2))
    with ingest(path) as (doc, info):
        result, _ = extract(doc, info)
        assert [p.page.index for p in result.pages] == [0, 1]
        assert "02" in extract(doc, info, 2)[0].pages[0].raw_text
        with pytest.raises(ProcessingError, match="JSON"):
            encode(result, limit=10)
        with pytest.raises(ProcessingError, match="budget"):
            extract(doc, info, max_chars=100)
        with pytest.raises(ProcessingError, match="outside"):
            extract(doc, info, 3)
        with pytest.raises(ProcessingError, match="Reduce DPI"):
            extract(doc, info, 1, RenderConfig(max_pixels=1))


def test_cleanup_on_limit(cases: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    closed = []
    original = pdf.PdfTextPage.close

    def track(t: pdf.PdfTextPage) -> None:
        original(t)
        closed.append(True)

    monkeypatch.setattr(pdf.PdfTextPage, "close", track)
    with ingest(cases / "columns.pdf") as pair, pytest.raises(ProcessingError):
        extract(*pair, max_chars=1)
    assert closed


def test_extract_cli(cases: Path, tmp_path: Path) -> None:
    path = cases / "columns.pdf"
    data = path.read_bytes()

    def cli(*args: str | Path) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [Path(sys.executable).with_name("docproof"), "extract", path, *args],
            check=False,
            capture_output=True,
            text=True,
            timeout=35,
        )

    summary = cli()
    assert summary.returncode == 0 and json.loads(summary.stdout)["blocks"] == 5
    target = tmp_path / "text.json"
    png = tmp_path / "boxes.png"
    assert cli("--overlay", png).returncode == 1 and not png.exists()
    assert cli("--max-chars", "1", "--output", target).returncode == 1
    assert not target.exists()
    args = ("--page", "1", "--output", target, "--overlay", png)
    assert cli(*args).returncode == 0
    stored = target.read_bytes()
    report = json.loads(stored)
    assert report["schema_version"] == "1.1"
    assert report["document"]["sha256"] == sha256(data).hexdigest()
    assert report["overlay"]["png_sha256"] == sha256(png.read_bytes()).hexdigest()
    assert cli(*args).returncode == 1 and target.read_bytes() == stored
    duplicate = tmp_path / "again.json"
    assert cli("--page", "1", "--output", duplicate, "--overlay", png).returncode == 1
    assert not duplicate.exists()
    assert (
        cli(
            "--page", "1", "--output", duplicate, "--overlay", tmp_path / "again.png"
        ).returncode
        == 0
    )
    assert duplicate.read_bytes() == stored and path.read_bytes() == data


def test_unavailable_index_retains_record(
    cases: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # All corpus indices round-trip. Simulate native sentinel returns locally.
    import pypdfium2.raw as api

    from docproof.text_adapter import character

    with (
        ingest(cases / "simple.pdf") as (doc, _),
        closing(doc[0]) as pg,
        closing(pg.get_textpage()) as text,
    ):
        monkeypatch.setattr(api, "FPDFText_GetTextIndexFromCharIndex", lambda t, i: -1)
        monkeypatch.setattr(api, "FPDFText_HasUnicodeMapError", lambda t, i: 1)
        record = character(text, 0)
        assert record.char == "A" and record.index == 0 and record.box
        assert record.text_index is None and record.map_error
        assert {"index_unmapped", "unicode_error"} <= set(record.warnings)


def test_excessive_blocks(tmp_path: Path) -> None:
    from reportlab.pdfgen.canvas import Canvas

    source = tmp_path / "long.pdf"
    canvas = Canvas(str(source), pagesize=(300, 13000), invariant=1)
    canvas.setFont("Helvetica", 10)
    for i in range(501):
        canvas.drawString(30, 40 + 24 * i, "A")
    canvas.save()
    with ingest(source) as pair, pytest.raises(ProcessingError, match="500 blocks"):
        extract(*pair)
