import base64
import json
import subprocess
import sys
from dataclasses import replace
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from typing import Any

import pytest
from PIL import Image

from docproof.evidence import ProcessingError
from docproof.extraction import extract
from docproof.ingestion import ingest
from docproof.math_crops import Options, localize, padded
from docproof.math_features import signals
from docproof.math_localization import deduplicate, detect
from scripts.math_cases import DEV, build
from scripts.text_cases import build as text_case


@pytest.fixture(scope="module")
def corpus(tmp_path_factory: pytest.TempPathFactory) -> Path:
    root = tmp_path_factory.mktemp("math")
    for name in DEV:
        (root / f"{name}.pdf").write_bytes(build(name)[0])
    return root


def report(corpus: Path, name: str) -> dict[str, Any]:
    with ingest(corpus / f"{name}.pdf") as pair:
        header, _, _ = localize(*pair, 1, Options()).partition(b"\0")
        page: dict[str, Any] = json.loads(header)["pages"][0]
        return page


def test_inline_evidence_and_single_variable(corpus: Path) -> None:
    candidates = report(corpus, "sentences")["candidates"]
    first = candidates[0]
    assert first["kind"] == "INLINE" and first["features"]["italic"]
    assert first["features"]["single"] and first["features"]["context"]
    assert first["score"] == sum(first["terms"].values())
    assert any(c["kind"] == "UNCERTAIN" for c in candidates)
    assert any(c["features"]["greek"] for c in candidates)
    assert all(c["box"][0] > 60 and c["box"][2] < 170 for c in candidates)


def test_pair_boundaries_and_numbers(corpus: Path) -> None:
    pairs = report(corpus, "pairs")["candidates"]
    assert len(pairs) == 10
    for i in range(0, 10, 2):
        a, b = sorted(pairs[i : i + 2], key=lambda c: c["box"][0])
        assert a["box"][2] < b["box"][0] and abs(a["box"][1] - b["box"][1]) < 6
    assert all(p["kind"] == "INLINE" for p in pairs)
    algebra = report(corpus, "algebra")["candidates"]
    assert len(algebra) == 10
    assert all(c["kind"] == "DISPLAY" and c["box"][2] < 460 for c in algebra)
    assert algebra[0]["features"]["relation"]
    intervals = report(corpus, "structures")["candidates"][-1]
    assert intervals["box"][2] > 190


def test_stacked_geometry_and_scripts(corpus: Path) -> None:
    rows = report(corpus, "stacks")["candidates"]
    assert len(rows[0]["lines"]) == 2 and rows[0]["objects"]
    assert len(rows[4]["objects"]) == 2 and len(rows[4]["lines"]) == 3
    assert (
        rows[5]["features"]["shift"] > 0.2 and rows[5]["features"]["size_ratio"] < 0.8
    )
    assert any(
        "aligned continuation" in c["provenance"][0]
        for c in report(corpus, "structures")["candidates"]
    )


def test_negative_and_unsupported(corpus: Path, tmp_path: Path) -> None:
    for name in ("notices", "ledger"):
        assert not report(corpus, name)["candidates"]
    (tmp_path / "image.pdf").write_bytes(text_case("image"))
    page = report(tmp_path, "image")
    assert page["status"] == "IMAGE_BASED_CONTENT_PRESENT"
    assert page["objects"][0]["kind"] == "image" and not page["candidates"]
    (tmp_path / "mapping.pdf").write_bytes(text_case("mapping"))
    assert "incomplete_mapping" in report(tmp_path, "mapping")["warnings"]


def test_suppression_and_unavailable_geometry(corpus: Path) -> None:
    with ingest(corpus / "algebra.pdf") as pair:
        p = extract(*pair)[0].pages[0]
        initial = detect(p, pair[1].sha256, [], "combined")[0]
        copy = replace(initial, id="other")
        assert deduplicate([initial, copy]) == [initial]
        assert "suppressed other" in initial.provenance[-1]
        p = replace(
            p, characters=[replace(c, box=None, font=None) for c in p.characters]
        )
        assert signals(p.characters)["italic"] is None
        assert not detect(p, pair[1].sha256, [], "combined")


def test_clamp_and_invalid_crop() -> None:
    assert padded((2, 3, 99, 77), (100, 80), 10) == (0, 0, 100, 80)
    for rect in ((1, 2, 1, 4), (3, 5, 1, 9), (-80, -90, -30, -20)):
        with pytest.raises(ProcessingError):
            padded(rect, (100, 80), 3)


def test_rotated_cropped_png(corpus: Path) -> None:
    with ingest(corpus / "turn.pdf") as pair:
        header, _, bundle = localize(*pair, 1, Options(crops=True)).partition(b"\0")
        page = json.loads(header)["pages"][0]
        assert page["page"]["rotation_clockwise"] == 90
        item = page["candidates"][0]
        crop = item["crop"]
        raw = base64.b64decode(json.loads(bundle)[item["id"]])
        assert sha256(raw).hexdigest() == crop["sha256"]
        with Image.open(BytesIO(raw)) as im:
            x, y, r, b = crop["pixels"]
            assert im.size == (r - x, b - y) and im.height > im.width
        left, bottom, right, top = crop["pdf_box"]
        assert left <= item["box"][0] < item["box"][2] <= right
        assert bottom <= item["box"][1] < item["box"][3] <= top


def test_localize_cli(corpus: Path, tmp_path: Path) -> None:
    source = corpus / "stacks.pdf"
    before = source.read_bytes()

    def cli(*args: str | Path) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [Path(sys.executable).with_name("docproof"), "localize", source, *args],
            capture_output=True,
            text=True,
            timeout=35,
        )

    assert json.loads(cli().stdout)["candidates"] == 10
    target = tmp_path / "result.json"
    crops = tmp_path / "crops"
    image = tmp_path / "review.png"
    args = ("--page", "1", "--output", target, "--crops-dir", crops, "--overlay", image)
    assert cli(*args, "--max-candidates", "2").returncode == 1
    assert not target.exists()
    assert cli(*args).returncode == 0
    assert image.exists() and len(list(crops.glob("*.png"))) == 10
    assert cli(*args).returncode == 1 and cli("--output", source).returncode == 1
    assert cli("--padding", "-1").returncode == 1
    assert cli("--max-chars", "2").returncode == 1
    assert cli("--overlay", tmp_path / "other.png").returncode == 1
    assert cli("--detector", "bad").returncode == 2
    other = tmp_path / "again.json"
    assert (
        cli(
            "--page",
            "1",
            "--output",
            other,
            "--crops-dir",
            tmp_path / "new",
            "--overlay",
            tmp_path / "new.png",
        ).returncode
        == 0
    )
    assert other.read_bytes() == target.read_bytes() and source.read_bytes() == before
