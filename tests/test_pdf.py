import json
import subprocess
import sys
from contextlib import closing
from hashlib import sha256
from io import BytesIO
from pathlib import Path

import pytest
from PIL import Image

from docproof.evidence import Limits, ProcessingError, RenderConfig, serialize
from docproof.ingestion import ingest
from docproof.rendering import pixel_box, render
from scripts.fixtures import fixture, generate


@pytest.fixture(scope="module")
def files(tmp_path_factory: pytest.TempPathFactory) -> Path:
    folder = tmp_path_factory.mktemp("cases")
    generate(folder)
    return folder


def cli(*args: str | Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [Path(sys.executable).with_name("docproof"), *args],
        capture_output=True,
        text=True,
        timeout=35,
        check=False,
    )


@pytest.mark.parametrize(
    ("name", "code"),
    [
        ("missing.pdf", "missing"),
        (".", "file"),
        ("empty.pdf", "empty"),
        ("fake.pdf", "format"),
        ("corrupt.pdf", "parser"),
        ("protected.pdf", "encrypted"),
    ],
)
def test_reject(files: Path, name: str, code: str) -> None:
    with pytest.raises(ProcessingError) as caught, ingest(files / name):
        pytest.fail("Invalid input accepted")
    assert caught.value.code == code


def test_extension_and_read(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    path = tmp_path / "math.txt"
    path.write_bytes(fixture())
    with pytest.raises(ProcessingError, match="extension"), ingest(path):
        pytest.fail()
    path = path.rename(tmp_path / "INPUT.PDF")
    with ingest(path) as (_, info):
        assert info.filename == path.name

    def deny(*args: object) -> None:
        raise PermissionError

    monkeypatch.setattr(Path, "open", deny)
    with pytest.raises(ProcessingError, match="Cannot read"), ingest(path):
        pytest.fail()


def test_limits_and_identity(files: Path) -> None:
    path = files / "multi.pdf"
    data = path.read_bytes()
    with ingest(path, Limits(len(data), 3)) as (doc, info):
        assert info.sha256 == sha256(data).hexdigest()
        assert info.size_bytes == len(data)
        assert [(p.index, p.number) for p in info.pages] == [(0, 1), (1, 2), (2, 3)]
        assert info.page_count == 3
        assert render(doc, info, 3)[1] != render(doc, info, 1)[1]
        report = serialize(info)
        assert json.loads(report)["schema_version"] == "1.0"
        assert str(files) not in report
    with ingest(path) as (_, again):
        assert serialize(again) == report
    assert path.read_bytes() == data == fixture(pages=3)
    with (
        pytest.raises(ProcessingError, match="bytes"),
        ingest(path, Limits(len(data) - 1)),
    ):
        pytest.fail()
    with (
        pytest.raises(ProcessingError, match="pages"),
        ingest(path, Limits(max_pages=2)),
    ):
        pytest.fail()


def test_default_page_limit(tmp_path: Path) -> None:
    path = tmp_path / "long.pdf"
    path.write_bytes(fixture(pages=21, blank=True))
    with pytest.raises(ProcessingError, match="20 pages"), ingest(path):
        pytest.fail()


@pytest.mark.parametrize(
    ("number", "dpi", "pixels", "code"),
    [
        (0, 144, 1, "page"),
        (2, 144, 1, "page"),
        (1, 0, 1, "scale"),
        (1, -1, 1, "scale"),
        (1, 601, 1, "scale"),
        (1, 144, 840 * 1320 - 1, "pixels"),
        (1, 72, 0, "scale"),
    ],
)
def test_render_limits(
    files: Path, number: int, dpi: int, pixels: int, code: str
) -> None:
    with (
        ingest(files / "math.pdf") as (doc, info),
        pytest.raises(ProcessingError) as caught,
    ):
        render(doc, info, number, RenderConfig(dpi, pixels))
    assert caught.value.code == code


@pytest.mark.parametrize(
    ("name", "dimensions"),
    [
        ("blank", (420, 660)),
        ("custom", (500, 700)),
        ("crop", (340, 550)),
        ("rotate-90", (550, 340)),
        ("rotate-180", (340, 550)),
        ("rotate-270", (550, 340)),
    ],
)
def test_render(files: Path, name: str, dimensions: tuple[int, int]) -> None:
    with ingest(files / f"{name}.pdf") as (doc, info):
        evidence, data = render(doc, info, 1)
        assert evidence.png_sha256 == sha256(data).hexdigest()
        assert (evidence.width_px, evidence.height_px) == tuple(
            2 * x for x in dimensions
        )
        with Image.open(BytesIO(data)) as image:
            assert image.format == "PNG"
            assert image.size == (evidence.width_px, evidence.height_px)
            assert (image.convert("L").getextrema() == (255, 255)) == (name == "blank")


@pytest.mark.parametrize(
    ("name", "rotation", "point", "expected_box"),
    [
        ("crop", 0, (20, 500), (20, 450, 60, 500)),
        ("rotate-90", 90, (50, 20), (50, 20, 100, 60)),
        ("rotate-180", 180, (320, 50), (280, 50, 320, 100)),
        ("rotate-270", 270, (500, 320), (450, 280, 500, 320)),
    ],
)
@pytest.mark.parametrize("scale", [1, 2, 1.25])
def test_transform(
    files: Path,
    name: str,
    rotation: int,
    point: tuple[int, int],
    expected_box: tuple[int, int, int, int],
    scale: float,
) -> None:
    with (
        ingest(files / f"{name}.pdf") as (doc, info),
        closing(doc[0]) as page,
        closing(page.render(scale, may_draw_forms=False)) as bitmap,
    ):
        meta = info.pages[0]
        assert meta.rotation_clockwise == rotation
        assert meta.media_box == (0, 0, 420, 660)
        assert meta.crop_box == meta.visible_box == (40, 60, 380, 610)
        mapping = bitmap.get_posconv(page)
        expected = tuple(x * scale for x in point)
        assert mapping.to_bitmap(60, 110) == pytest.approx(expected, abs=1)
        box = pixel_box(mapping, (60, 110, 100, 160), bitmap.width, bitmap.height)
        assert box == pytest.approx(tuple(x * scale for x in expected_box), abs=1)
        for x, y in [(40, 60), (380, 610), (76.3, 540.2)]:
            back = mapping.to_page(*mapping.to_bitmap(x, y))
            assert back == pytest.approx((x, y), abs=0.51 / scale)
        with pytest.raises(ProcessingError, match="visible"):
            pixel_box(mapping, (0, 0, 1, 1), bitmap.width, bitmap.height)


def test_cli_evidence(files: Path, tmp_path: Path) -> None:
    source = files / "math.pdf"
    original = source.read_bytes()
    target = tmp_path / "nested" / "evidence.json"
    result = cli("inspect", source, "--output", target)
    assert result.returncode == 0 and not result.stdout
    assert target.read_text() == cli("inspect", source).stdout
    assert json.loads(target.read_text())["filename"] == "math.pdf"
    png = tmp_path / "out.png"
    result = cli("render", source, "--page", "1", "--dpi", "72", "--output", png)
    assert result.returncode == 0
    assert (
        json.loads(result.stdout)["png_sha256"] == sha256(png.read_bytes()).hexdigest()
    )
    with Image.open(png) as image:
        assert image.size == (420, 660)
    for existing in (target, png, source):
        before = existing.read_bytes()
        failed = cli("inspect", source, "--output", existing)
        assert failed.returncode == 1 and "already exists" in failed.stderr
        assert existing.read_bytes() == before
    assert source.read_bytes() == original


@pytest.mark.parametrize(
    "args",
    [
        ("inspect", "fake.pdf"),
        ("inspect", "math.pdf", "--max-bytes", "5"),
        ("inspect", "multi.pdf", "--max-pages", "2"),
        ("render", "math.pdf", "--page", "0"),
        ("render", "math.pdf", "--page", "1", "--max-pixels", "10"),
        ("render", "math.pdf", "--page", "1", "--dpi", "0"),
    ],
)
def test_cli_failure(files: Path, tmp_path: Path, args: tuple[str, ...]) -> None:
    output = tmp_path / "file"
    result = cli(args[0], files / args[1], *args[2:], "--output", output)
    assert result.returncode == 1 and not result.stdout
    assert "error:" in result.stderr and "Traceback" not in result.stderr
    assert not output.exists()


def test_fixture_reproduction(files: Path, tmp_path: Path) -> None:
    generate(tmp_path)
    assert {p.name: p.read_bytes() for p in tmp_path.iterdir()} == {
        p.name: p.read_bytes() for p in files.iterdir()
    }


def test_side_limit(tmp_path: Path) -> None:
    path = tmp_path / "strip.pdf"
    path.write_bytes(fixture(blank=True, size=(10000, 20)))
    with (
        ingest(path) as (doc, info),
        pytest.raises(ProcessingError, match="Reduce DPI"),
    ):
        render(doc, info, 1)


def test_render_anchors_and_replay(files: Path) -> None:
    with ingest(files / "rotate-90.pdf") as (doc, info):
        report, png = render(doc, info, 1)
        assert report.coordinates.top_left_pdf == pytest.approx((40, 60))
        assert report.coordinates.top_right_pdf == pytest.approx((40, 610))
        assert report.coordinates.bottom_left_pdf == pytest.approx((380, 60))
        assert (report, png) == render(doc, info, 1)


def test_worker_timeout(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    from docproof.cli import main

    output = tmp_path / "report.json"
    monkeypatch.setattr(
        sys, "argv", ["docproof", "inspect", "x.pdf", "--output", str(output)]
    )

    def timeout(*args: object, **kwargs: object) -> None:
        raise subprocess.TimeoutExpired("worker", 30)

    monkeypatch.setattr(subprocess, "run", timeout)
    with pytest.raises(SystemExit, match="30 seconds"):
        main()
    assert not output.exists()
