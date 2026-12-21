"""Offline unit tests. No model or optional runtime is required."""

import json
import subprocess
import sys
from hashlib import sha256
from io import BytesIO
from pathlib import Path

import pytest
from PIL import Image

from docproof.recognize import (
    LIMIT,
    MAX_BYTES,
    SUCCESS,
    Local,
    Record,
    checked,
    infer,
    prepare,
    serialize,
)
from scripts.evaluate_recognition import measure, normalize, summarize


def png(w: int = 40, h: int = 18) -> bytes:
    buf = BytesIO()
    image = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    image.putpixel((w // 2, h // 2), (0, 0, 0, 255))
    image.save(buf, "PNG")
    return buf.getvalue()


class Fake:
    def __init__(self, text: str, ids: list[int]) -> None:
        self.text = text
        self.ids = ids

    def generate(self, image: Image.Image) -> tuple[str, list[int]]:
        if not self.ids:
            raise RuntimeError("inference failed")
        return self.text, self.ids


def test_rgba_and_limits() -> None:
    raw = png()
    image, info = prepare(raw)
    assert info["dimensions"] == [40, 18] and info["aspect_changed"]
    assert image.mode == "RGB" and image.size == (384, 384)
    assert image.getpixel((0, 0)) == (255, 255, 255)
    assert min(image.convert("L").tobytes()) < 100
    for data in (b"wrong", raw + b" " * MAX_BYTES, png(4097, 2), png(1500, 1500)):
        assert infer(Fake("x", [1, 2]), data)["status"] == "UNSUPPORTED_INPUT"


def test_mock_contract_and_raw() -> None:
    raw = png()
    original = r"  \frac {x} {a-b}  "
    result = infer(Fake(original, [1, 18, 2]), raw)
    assert result["status"] == SUCCESS and result["confidence"] is None
    assert result["input_sha256"] == sha256(raw).hexdigest()
    assert json.loads(serialize(result))["raw"] == original
    assert serialize(result) == serialize(dict(reversed(list(result.items()))))
    assert infer(Fake("", [1, 2]), raw)["status"] == "EMPTY_OUTPUT"
    assert infer(Fake("x", [1] + [5] * LIMIT), raw)["status"] == "OUTPUT_TRUNCATED"
    assert (
        infer(Fake("x", [1] + [5] * (LIMIT + 1)), raw)["status"] == "INFERENCE_FAILED"
    )
    assert infer(Fake("", []), raw)["status"] == "INFERENCE_FAILED"


def test_missing_and_corrupt(tmp_path: Path) -> None:
    assert (
        Local(tmp_path / "missing", tmp_path).run(tmp_path)["status"]
        == "DEPENDENCIES_UNAVAILABLE"
    )
    cli = Local(Path(sys.executable), tmp_path / "absent")
    assert cli.run(tmp_path)["status"] == "MODEL_UNAVAILABLE"
    artifact = tmp_path / "wrong"
    artifact.write_bytes(b"x")
    with pytest.raises(ValueError):
        checked(artifact, dict(size=1, sha256="0" * 64))
    with pytest.raises(FileNotFoundError):
        checked(tmp_path / "absent", dict(size=2))


def test_timeout_resets_worker(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("docproof.recognize.select.select", lambda *args: ([], [], []))
    client = Local(Path(sys.executable), tmp_path)
    assert client.run(tmp_path)["status"] == "INFERENCE_TIMEOUT"
    assert client.child is None


def test_cli_refuses_overwrite(tmp_path: Path) -> None:
    path = tmp_path / "one.png"
    path.write_bytes(png())
    target = tmp_path / "report.json"
    cmd = [
        sys.executable,
        "-m",
        "docproof.recognize",
        str(path),
        "--model",
        "pix2text",
        "--model-dir",
        str(tmp_path / "none"),
        "--python",
        sys.executable,
        "--output",
        str(target),
    ]
    assert subprocess.run(cmd, capture_output=True).returncode == 1
    assert json.loads(target.read_bytes())["status"] == "MODEL_UNAVAILABLE"
    target.write_bytes(b"existing")
    assert subprocess.run(cmd, capture_output=True).returncode == 1
    assert target.read_bytes() == b"existing"


def test_conservative_comparison() -> None:
    assert normalize("x ^ { 2 }") == normalize("x^{2}")
    assert normalize(r"\alpha x") != normalize(r"\alphax")
    assert normalize(r"\text{a b}") != normalize(r"\text{ab}")
    for a, b in [
        ("x^2", "x^3"),
        ("x_1", "x1"),
        ("-x", "x"),
        ("x^{12}", "x^12"),
        ("a+b", "a-b"),
    ]:
        assert normalize(a) != normalize(b)
    row = measure("x^3", dict(raw="x^2", status=SUCCESS))
    assert row["normalized_edit"] == pytest.approx(1 / 3)
    assert measure("", dict(raw="", status="EMPTY_OUTPUT"))["normalized_edit"] == 0
    assert measure("x", dict(raw=None, status="EMPTY_OUTPUT"))["normalized_edit"] == 1


def test_missing_counts_against_end_to_end() -> None:
    a: Record = dict(status=SUCCESS, raw="a + b", wall_ms=8, cold=True)
    b: Record = dict(status="MISSING_CROP")
    stats = summarize([dict(**r, metrics=measure("a+b", r)) for r in [a, b]])
    assert stats["available"] == stats["normalized_exact"] == 1
    assert stats["total"] == 2 and stats["raw_exact"] == 0
    assert stats["missing"] == 1 and stats["failed"] == 0
