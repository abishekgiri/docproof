"""Development fixtures only. No final-set feedback into detector design."""

import json
import subprocess
import sys
from hashlib import sha256
from pathlib import Path
from random import Random

import pytest

from docproof.adaptive import constrain, experiment, request
from docproof.evidence import Box, ProcessingError
from docproof.ingestion import ingest
from docproof.math_crops import Options
from docproof.math_evaluation import match
from scripts.assignment import assign
from scripts.corpus import draw
from scripts.math_cases import build
from scripts.robustness import aggregate, score
from scripts.text_cases import build as text_case


def test_match_priorities_and_limits() -> None:
    a: Box = (0, 0, 10, 10)
    b: Box = (4, 0, 14, 10)
    # The sole perfect edge outweighs two .429 edges. Count wins.
    assert assign([a, (-4, 0, 6, 10)], [a, b], 0.4) == {0: 1, 1: 0}
    assert assign([b, a], [a, b], 0.4) == {0: 1, 1: 0}
    for _ in range(2):
        assert assign([a] * 31, [a] * 30, 0.5) == dict(enumerate(range(30)))
    for n, m, t in [(101, 0, 0.5), (0, 201, 0.5), (1, 1, 0)]:
        with pytest.raises(ValueError):
            assign([a] * n, [a] * m, t)


def test_assignment_oracle() -> None:
    rng = Random(42)

    def boxes() -> list[Box]:
        return [(x, 0, x + 10, 10) for x in rng.choices(range(20), k=rng.randrange(8))]

    for _ in range(200):
        pred, refs = boxes(), boxes()
        t = rng.choice([0.5, 0.75])
        assert assign(pred, refs, t) == match(pred, refs, t)


def test_crop_metrics() -> None:
    box = (0, 0, 10, 10)
    tag = (9, 2, 12, 4)
    label = dict(
        kind="inline",
        box=box,
        critical={"minus": (8, 1, 10, 2)},
        medium="text",
        complex=False,
        number=tag,
    )
    item = dict(
        box=box,
        indices=[0],
        crop=dict(pdf_box=(0, 0, 9.5, 10), status="POSSIBLE_CONTAMINATION"),
    )
    data = dict(
        pages=[dict(candidates=[item])],
        source=dict(
            pages=[
                dict(
                    characters=[
                        dict(index=0, char="x", box=box),
                        dict(index=1, char="(", box=tag),
                    ]
                )
            ]
        ),
    )
    ann = dict(labels=[label], table=[])
    metrics = aggregate([score(data, ann, 0.5, True)])
    assert metrics["proxy"] == metrics["recall"] == 1
    assert metrics["retention"] == metrics["matched_complete"] == 0
    assert metrics["counts"]["number"] == 1
    item["crop"] = {}
    c = score(data, ann, 0.5, True)["counts"]
    assert c["lost"] == c["failed"] == 1


def test_margin_and_guard() -> None:
    rect = (10, 12, 50, 30)
    margins = list(request(rect, 24, False))
    assert request(rect, 24, True)[1] > margins[1]
    assert request(rect, 48, False)[0] > margins[0]
    constrain(rect, margins, (53, 14, 60, 25))
    assert margins[2] == 2 < margins[0]
    constrain(rect, margins, (12, 30, 18, 38))
    assert margins[3] == 1


def test_context_and_integrity(tmp_path: Path) -> None:
    for name, count in [("timetable", 0), ("register", 8)]:
        path = tmp_path / (name + ".pdf")
        raw = draw(name, False)[0]
        path.write_bytes(raw)
        with ingest(path) as pair:
            opts = Options(detector="combined-v2", crops=True)
            data = experiment(*pair, 1, opts, True, True)
            report = json.loads(data.split(b"\0")[0])
            page = report["pages"][0]
            assert len(page["candidates"]) == count < len(page["original"])
            if count:
                assert "identifier or subtraction" in page["candidates"][0]["warnings"]
                with pytest.raises(ProcessingError):
                    experiment(*pair, 1, Options(max_candidates=1), True, True)
            assert sha256(path.read_bytes()).hexdigest() == report["document"]["sha256"]
            assert path.read_bytes() == raw


def test_adaptive_pdf(tmp_path: Path) -> None:
    for name in ("turn", "stacks", "algebra", "pairs", "image"):
        path = tmp_path / (name + ".pdf")
        path.write_bytes(text_case(name) if name == "image" else build(name)[0])
        with ingest(path) as pair:
            result = experiment(
                *pair, 1, Options(detector="combined-v2", crops=True), True, True
            )
            page = json.loads(result.split(b"\0")[0])["pages"][0]
            items = page["candidates"]
            if name == "image":
                assert not items and page["status"] == "UNSUPPORTED_SOURCE"
                assert page["objects"][0]["kind"] == "image"
                continue
            assert items
            for item in items:
                crop = item["crop"]
                assert min(crop["actual"]) >= 0 and crop["sha256"]
                assert all(
                    a <= b
                    for a, b in zip(crop["actual"], crop["requested"], strict=True)
                )
            if name == "stacks":
                assert any(len(c["objects"]) == 2 for c in items)
                assert any(c["features"].get("shift", 0) > 0.2 for c in items)
            if name == "pairs":
                assert len(items) == 10
            if name == "algebra":
                assert all(c["crop"]["pdf_box"][2] < 460 for c in items)


def test_cli_legacy_and_exclusive(tmp_path: Path) -> None:
    path = tmp_path / "sample.pdf"
    path.write_bytes(build("sentences")[0])
    command = [str(Path(sys.executable).with_name("docproof")), "localize", str(path)]
    for mode, schema in [([], "2.0"), (["--adaptive"], "2.1")]:
        out = tmp_path / (schema + ".json")
        args = (
            command
            + mode
            + ["--output", str(out), "--crops-dir", str(tmp_path / schema)]
        )
        subprocess.run(args, check=True)
        raw = out.read_bytes()
        assert json.loads(raw)["schema_version"] == schema
        assert subprocess.run(args, capture_output=True).returncode == 1
        assert out.read_bytes() == raw


def test_dense_inline_pdf_and_script_ink(tmp_path: Path) -> None:
    from reportlab.pdfgen.canvas import Canvas

    from scripts.evaluate_math import contains

    path = tmp_path / "dense.pdf"
    canvas = Canvas(str(path), invariant=1)
    for i in range(5):
        canvas.drawString(
            24, 600 - i * 17, f"Compare a = {i}, b = {i + 1}, c = {i + 2}."
        )
    canvas.save()
    with ingest(path) as pair:
        opts = Options(detector="combined-v2", crops=True)
        header = experiment(*pair, 1, opts, True, True).split(b"\0")[0]
        items = json.loads(header)["pages"][0]["candidates"]
        assert len(items) == 15
        assert all(c["kind"] == "INLINE" for c in items)
        assert any(c["crop"]["reduced_for_neighbors"] for c in items)
    path = tmp_path / "scripts.pdf"
    path.write_bytes(build("stacks")[0])
    with ingest(path) as pair:
        header = experiment(*pair, 1, opts, True, True).split(b"\0")[0]
        data = json.loads(header)
        chars = data["source"]["pages"][0]["characters"]
        for c in data["pages"][0]["candidates"][5:]:
            assert len(c["indices"]) >= 2
            assert all(
                contains(c["crop"]["pdf_box"], chars[i]["box"])
                for i in c["indices"]
                if chars[i]["box"]
            )
