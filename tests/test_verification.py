"""Real authored PDFs except where an observation is explicitly replaced."""

import json
import subprocess
import sys
from dataclasses import replace
from pathlib import Path

import pytest

from docproof.math_evidence import convert, encode, parse
from docproof.source_region import (
    Record,
    Region,
    bind,
    capture,
    collect,
    digest,
    inspect_record,
)
from docproof.verification import (
    BAD,
    FAILED,
    PASS,
    REVIEW,
    UNSUPPORTED,
    alignment,
    evaluate,
    project,
)
from docproof.verify import run
from scripts.evaluate_verification import metrics
from scripts.verification_cases import draw


def region_for(tmp_path: Path, kind: str, layout: str) -> tuple[Region, Record]:
    data, rect = draw(dict(family="demo", kind=kind, layout=layout, inline=False))
    path = tmp_path / "test.pdf"
    path.write_bytes(data)
    found: list[Region] = []

    def receive(sha: str, crop: bytes, region: Region) -> None:
        assert sha == digest(data)
        (tmp_path / "crop.png").write_bytes(crop)
        found.append(region)

    capture(path, 1, rect, 0, "READY_FOR_RECOGNITION", receive)
    return found[0], bind(
        digest(data),
        1,
        rect,
        digest((tmp_path / "crop.png").read_bytes()),
        layout,
        "READY_FOR_RECOGNITION",
        model="manual",
        revision="1",
    )


def check(region: Region, raw: str) -> Record:
    return evaluate(region, convert(parse(raw)), {})


def test_receipt_rejects_stale_and_extra_fields(tmp_path: Path) -> None:
    _, d = region_for(tmp_path, "line", "A-B")
    r = d["recognition"]
    for record in [
        dict(d, math_sha256="0"),
        dict(d, reference="A-B"),
        dict(d, schema="old"),
        dict(d, recognition=dict(r, raw="A+B")),
        dict(d, recognition=dict(r, revision="old")),
        dict(d, region=dict(d["region"], index=2)),
        dict(d, region=dict(d["region"], pixels=[0, 0, 2, 3])),
        dict(d, recognition=dict(r, input_sha256="0")),
    ]:
        raw = encode(record)
        with pytest.raises(ValueError):
            inspect_record(raw, digest(raw))
    with pytest.raises(KeyError):
        inspect_record(b"{}", digest(b"{}"))


def test_real_worker_identity_and_label_free_cli(tmp_path: Path) -> None:
    _, d = region_for(tmp_path, "line", "D=6")
    pdf = tmp_path / "test.pdf"
    crop = tmp_path / "crop.png"
    receipt = tmp_path / "receipt.json"
    receipt.write_bytes(encode(d))
    pin = digest(encode(d))
    original = pdf.read_bytes()
    a, _ = run(pdf, receipt, crop, pin)
    assert a["decision"] == PASS and not a["unresolved"]
    (tmp_path / "annotation.json").write_text('{"reference":"unrelated"}')
    assert run(pdf, receipt, crop, pin)[0] == a
    out = tmp_path / "report.json"
    cmd = [
        sys.executable,
        "-m",
        "docproof.verify",
        "--source",
        str(pdf),
        "--crop",
        str(crop),
        "--recognition",
        str(receipt),
        "--receipt-sha256",
        pin,
        "--output",
        str(out),
    ]
    assert subprocess.run(cmd, check=False).returncode == 0
    assert out.read_bytes() == encode(a)
    assert subprocess.run(cmd, check=False).returncode == 2
    assert subprocess.run([*cmd, "--reference", "D=6"], check=False).returncode == 2
    assert pdf.read_bytes() == original
    assert run(pdf, receipt, crop, "wrong")[0]["decision"] == FAILED
    for page, rect in [(2, d["region"]["pixels"]), (1, [10, 10, 80, 80])]:
        wrong = bind(
            digest(original),
            page,
            rect,
            d["crop_sha256"],
            "D=6",
            "READY_FOR_RECOGNITION",
        )
        receipt.write_bytes(encode(wrong))
        assert run(pdf, receipt, crop, digest(encode(wrong)))[0]["decision"] == FAILED
    receipt.write_bytes(encode(d))
    pdf.write_bytes(original + b" ")
    assert run(pdf, receipt, crop, pin)[0]["decision"] == FAILED
    pdf.write_bytes(original)
    crop.write_bytes(b"changed")
    assert run(pdf, receipt, crop, pin)[0]["decision"] == FAILED


def test_inventory_and_order(tmp_path: Path) -> None:
    region, _ = region_for(tmp_path, "line", "P-Q")
    assert check(region, "P-Q")["decision"] == PASS
    for raw in ("P", "P-QZ", r"P\cdot Q", "P-R", "Q-P"):
        assert check(region, raw)["decision"] == BAD
    r = check(region, "Q-P")
    assert r["methods"]["B"] == PASS and r["methods"]["C"] == BAD
    first = r["checks"]["order"]["evidence"]["steps"][0]
    assert first["span"] == (0, 1) and first["observed"] == "P"
    repeated, _ = region_for(tmp_path, "line", "xx")
    assert check(repeated, "x")["checks"]["order"]["evidence"]["ambiguous"]


def test_script_and_fraction_roles(tmp_path: Path) -> None:
    for good, wrong in [
        ("w^2", ["w^3", "w", "2^w", "w_2"]),
        ("c_i", ["c_j", "c", "c^i"]),
    ]:
        region, _ = region_for(tmp_path, "script", good)
        assert check(region, good)["decision"] == PASS
        for raw in wrong:
            assert check(region, raw)["decision"] == BAD
    f, _ = region_for(tmp_path, "frac", "r/s")
    assert check(f, r"\frac r s")["decision"] == PASS
    r = check(f, r"\frac s r")
    assert r["methods"]["B"] == PASS and r["decision"] == BAD
    assert (
        r["checks"]["spatial"]["evidence"]["comparison"]["observed"]["numerator"] == "r"
    )


def test_complex_layouts_never_auto_pass(tmp_path: Path) -> None:
    for kind, s, raw in [
        ("root", "x+1", r"\sqrt x+1"),
        ("sum", "j=0|n|x", r"\sum^n x"),
        ("matrix", "12|34", r"\begin{matrix}1&2\end{matrix}"),
        ("rows", "x=1|y=2", r"\begin{aligned}x&=1\end{aligned}"),
    ]:
        region, _ = region_for(tmp_path, kind, s)
        report = check(region, raw)
        assert report["decision"] != PASS
        if kind in ("rows", "matrix"):
            assert report["checks"]["spatial"]["status"] == "MISMATCH"


def test_weak_sources_and_missing_prediction(tmp_path: Path) -> None:
    for kind in ("hidden", "duplicate", "raster", "vector", "clipped"):
        r, _ = region_for(tmp_path, kind, "M-N")
        assert check(r, "M-N")["decision"] in (REVIEW, UNSUPPORTED)
    r, _ = region_for(tmp_path, "line", "5+9")
    assert check(r, "")["decision"] == REVIEW
    assert check(r, r"\input{dummy}")["decision"] == UNSUPPORTED
    assert (
        check(replace(r, boundary=["AMBIGUOUS_BOUNDARY"]), "5+9")["decision"] == REVIEW
    )


def test_simulated_mapping_rotation_and_uncertainty(tmp_path: Path) -> None:
    region, _ = region_for(tmp_path, "line", "x=3")
    chars = [o.native for o in region.observations]
    for c in [
        replace(chars[0], map_error=True),
        replace(chars[0], generated=True),
        replace(chars[0], char="�"),
        replace(chars[0], render_mode=3),
        replace(chars[0], box=None),
        replace(chars[0], angle_radians=1.57),
    ]:
        r = collect(
            region.page, region.box, [c, *chars[1:]], [], "READY_FOR_RECOGNITION", []
        )
        assert check(r, "x=3")["decision"] != PASS
    assert (
        check(replace(region, page=replace(region.page, rotation_clockwise=90)), "x=3")[
            "decision"
        ]
        == UNSUPPORTED
    )


def test_bounds_and_failure(tmp_path: Path) -> None:
    region, _ = region_for(tmp_path, "line", "x")
    tree = parse("a" * 129).tree
    assert tree
    with pytest.raises(ValueError):
        project(tree)
    with pytest.raises(ValueError):
        alignment(region.observations * 129, [])
    with pytest.raises(ValueError):
        check(replace(region, observations=region.observations * 129), "x")


def test_metrics_distinguish_abstention_and_error() -> None:
    rows = [
        dict(group="mutation", correct=c, methods={"E": s})
        for c, s in [
            (False, PASS),
            (False, BAD),
            (False, REVIEW),
            (True, BAD),
            (True, PASS),
            (True, PASS),
            (None, REVIEW),
        ]
    ]
    m = metrics(rows, "E")
    assert m["risk"] == [1, 3] and m["coverage"] == [3, 7] and m["workload"] == [4, 7]
    assert m["false_accept"] == [1, 3] and m["false_mismatch"] == [1, 3]
    assert (
        m["recall"] == [1, 3] and m["precision"] == [1, 2] and m["intercept"] == [2, 3]
    )
    assert metrics([], "E")["risk"] == [None, 0]


def test_frozen_split_and_missing_crops() -> None:
    data = json.loads(
        Path("docs/research/verification-dataset-manifest.json").read_bytes()
    )
    dev = {r["family"] for r in data if r["split"] == "dev"}
    final = {r["family"] for r in data if r["split"] == "final"}
    assert dev.isdisjoint(final) and len({r["reference"] for r in data}) == len(data)
    pilot = json.loads(Path("docs/research/phase2b-results.json").read_bytes())
    assert sum(r["status"] == "MISSING_CROP" for r in pilot["rows"]) == 2


def test_actual_rotated_and_cropped_pages(tmp_path: Path) -> None:
    from reportlab.pdfgen.canvas import Canvas

    for turn in (0, 90):
        path = tmp_path / f"turn{turn}.pdf"
        canvas = Canvas(str(path), pagesize=(200, 200), invariant=1)
        canvas.setPageRotation(turn)
        canvas.setCropBox((10, 10, 190, 190))
        canvas.drawString(50, 70, "x+3")
        canvas.save()
        found: list[Region] = []

        def save(
            doc: str, crop: bytes, region: Region, dest: list[Region] = found
        ) -> None:
            dest.append(region)

        capture(path, 1, (0, 0, 360, 360), 0, "READY_FOR_RECOGNITION", save)
        assert found[0].box == pytest.approx((10, 10, 190, 190))
        result = check(found[0], "x+3")
        if turn:
            assert result["decision"] == UNSUPPORTED
        else:
            assert result["decision"] == PASS
