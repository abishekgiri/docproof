"""Exercise the research workflow exclusively with simulated decisions."""

import shutil
from pathlib import Path
from xml.etree import ElementTree

import pytest

from docproof.math_evidence import encode
from docproof.review_export import coverage, export, mapping
from docproof.review_store import append, history, obj, package, prepare, preview
from docproof.review_ui import METRICS
from docproof.source_region import Record, digest
from scripts.review_demo import sample
from scripts.review_study import design, metrics, schedule


@pytest.fixture(scope="module")
def frozen(tmp_path_factory: pytest.TempPathFactory) -> Path:
    root = tmp_path_factory.mktemp("review")
    source, plan = sample(root)
    plan.update(
        schema="plan-1",
        document=digest(source.read_bytes()),
        title='<script src="https://invalid/">',
    )
    (root / "index.json").write_bytes(encode(plan))
    prepare(source, root, root / "copy", True)
    return root


@pytest.fixture
def path(frozen: Path, tmp_path: Path) -> Path:
    return shutil.copytree(frozen / "copy", tmp_path / "review") / "manifest.json"


def act(path: Path, raw: str, action: str, key: str = "m1", head: str = "") -> Record:
    d = package(path)
    events = history(path, d)
    return append(
        path,
        head or (events[-1]["id"] if events else d["pin"]),
        key,
        raw,
        action,
        "Sim",
        "<script>",
        "assisted",
        METRICS,
    )


def test_binding(frozen: Path, path: Path) -> None:
    deck = package(path)
    assert deck["document"] == digest((frozen / "algebra.pdf").read_bytes())
    assert deck["items"]["m1"]["initial"] == "NOT_REVIEWED"
    assert coverage(deck, [])["supplied_manual"] == 5
    with pytest.raises(ValueError, match="Wrong document"):
        prepare(sample(path.parent, True)[0], frozen, path.parent / "wrong")
    for name in ["source.pdf", "m1.png", "m1.receipt", "m1.json", "m1.math"]:
        asset = path.parent / name
        data = asset.read_bytes()
        asset.write_bytes(data + b" ")
        with pytest.raises(ValueError):
            package(path)
        asset.write_bytes(data)
    (path.parent / "m1.receipt").rename(path.parent / "missing")
    with pytest.raises((ValueError, OSError)):
        package(path)


def test_invalid_package(path: Path) -> None:
    deck = obj(path.read_bytes())
    deck["items"]["../escape"] = deck["items"].pop("m1")
    path.write_bytes(encode(deck))
    with pytest.raises(ValueError, match="identifier"):
        package(path)
    for payload in [b"{", b'{"x":0,"x":0}', b" " * 1000001]:
        path.write_bytes(payload)
        with pytest.raises(ValueError):
            package(path)


def test_revisions(path: Path) -> None:
    d = package(path)
    original = d["items"]["m1"]["raw"]
    act(path, original, "start")
    act(path, original, "defer")
    with pytest.raises(ValueError, match="Stale"):
        act(path, original, "confirm", head=d["pin"])
    with pytest.raises(ValueError, match="proposal"):
        act(path, "A-B", "confirm")
    for raw in [r"\input{x}", r"\unknown{a}", "<script/>", r"\frac{a}", "x" * 4097]:
        with pytest.raises(ValueError):
            act(path, raw, "propose")
    proposal = act(path, "A-B", "propose")
    assert proposal["recheck"] and proposal["before"] == original
    done = act(path, "A-B", "confirm")
    assert (
        done["prior"] == proposal["id"]
        and coverage(d, history(path, d))["confirmed"] == 1
    )
    act(path, "A+B", "propose")
    assert coverage(d, history(path, d))["confirmed"] == 0
    act(path, "A+B", "unresolved")
    log = history(path, d)
    assert len(log) == 6 and all(e["original"] == original for e in log)
    log[1]["note"] = "modified"
    (path.parent / "events.json").write_bytes(
        encode(dict(manifest=d["pin"], events=log))
    )
    with pytest.raises(ValueError, match="chain"):
        history(path, d)


def test_mapping_and_modes(path: Path) -> None:
    out = path.parent / "draft"
    export(path, "draft", out)
    html = out.read_text()
    assert "Research draft" in html and "Unverified" in html
    assert html.count("<math ") == 5 and html.count('href="#ref-m1"') == 1
    assert (
        "<article><h2>" in html
        and "<p>Start with" in html
        and 'display="block"' in html
    )
    assert "<script" not in html and "&lt;script" in html
    with pytest.raises(FileExistsError):
        export(path, "draft", out)
    with pytest.raises(ValueError):
        export(path, "simulation", path.parent / "early")
    d = package(path)
    for k, item in d["items"].items():
        assert act(path, item["raw"], "confirm", k)["status"] == "HUMAN_CONFIRMED"
    export(path, "simulation", path.parent / "ok")
    with pytest.raises(ValueError, match="Simulation"):
        export(path, "reviewed", path.parent / "blocked")
    d["flow"][0].append(d["flow"][0][-1])
    with pytest.raises(ValueError):
        mapping(path, d)


def test_partial_and_missing(path: Path) -> None:
    deck = obj(path.read_bytes())
    deck.update(flow=[], gaps=["<img src='//invalid'>"])
    path.write_bytes(encode(deck))
    (path.parent / "events.json").write_bytes(
        encode(dict(manifest=digest(path.read_bytes()), events=[]))
    )
    out = path.parent / "partial"
    export(path, "draft", out)
    html = out.read_text()
    assert "Original line evidence" in html
    assert "Partial research draft" in html and "Mixed line" in html
    assert "<img src='//invalid'>" not in html and "placement unresolved" in html
    assert not preview("", "inline").validation
    assert not preview('<!ENTITY a SYSTEM "file:///etc/passwd">', "display").validation
    tree = ElementTree.fromstring(preview(r"\frac{x^2}{y}", "inline").xml or "")
    ns = "{http://www.w3.org/1998/Math/MathML}"
    assert tree.find(f".//{ns}mfrac//{ns}msup") is not None


def test_counterbalance_and_attrition() -> None:
    tasks = design()
    assert len({t["source"] for t in tasks}) == 36
    a, b = schedule(tasks, False), schedule(tasks, True)
    assert all(
        x["task"] == y["task"] and x["condition"] != y["condition"]
        for x, y in zip(a, reversed(b), strict=True)
    )
    assert sum(t["cohort"] == "natural" for t in tasks) == 24
    row: Record = dict(
        state="CORRECTED_AND_CONFIRMED",
        original=False,
        final=True,
        detected=True,
        changed=True,
        critical=True,
        edits=1,
        inspections=1,
        active_ms=100,
        elapsed_ms=150,
    )
    result = metrics(
        [
            row,
            dict(row, state="DEFERRED", final=None, detected=False),
            dict(row, state="NOT_REVIEWED", original=None, active_ms=None, final=None),
        ]
    )
    assert result["final_correct"] == [1, 3] and result["judged_correct"] == [1, 1]
    assert result["deferred"] == [1, 3] and result["critical_detection"] == [1, 2]
    assert result["ms_per_correct"] is None and result["active_ms"] == 200
