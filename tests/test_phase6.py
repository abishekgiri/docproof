"""All participant records here are synthetic software tests."""

from pathlib import Path

import pytest

from docproof.math_evidence import encode
from docproof.review_store import obj
from docproof.source_region import Record, digest
from scripts.access_probe import build
from scripts.external_eval import DATA, PIN, SYSTEM, check
from scripts.external_score import aggregate, fscore, references
from scripts.pilot import analysis, schedules
from scripts.review_study import design


def test_identity_and_external_provenance(tmp_path: Path) -> None:
    check(DATA, PIN)
    d = obj(DATA.read_bytes())
    check(SYSTEM, d["system"])
    for line in SYSTEM.read_text().splitlines():
        sha, name = line.split("  ")
        check(Path(name), sha)
    assert len({p["source"] for p in d["pages"]}) == 12
    assert sum(len(p["regions"]) for p in d["pages"]) == 177
    assert all(
        p["credit"] and p["license"] and p["url"].startswith("https://")
        for p in d["pages"]
    )
    f = tmp_path / "ref"
    f.write_bytes(b"{}")
    with pytest.raises(ValueError):
        references(d, f)
    with pytest.raises(ValueError):
        references(dict(d, references=digest(f.read_bytes())), f)
    f.write_bytes(encode({"0": "x"}))
    assert references(
        dict(pages=[dict(regions=[dict(id=0)])], references=digest(f.read_bytes())), f
    ) == {"0": "x"}


def test_denominators_and_missing_truth() -> None:
    assert fscore(0, 0, 2)["precision"] is None
    assert fscore(0, 0, 2)["recall"] == 0
    row: Record = dict(
        methods=dict.fromkeys("ABCDE", "REVIEW_REQUIRED"),
        group="A",
        success=True,
        correct=None,
        parse="x",
        issue=None,
        exact=False,
        normal=False,
        valid=False,
        wall=3,
        rss=7,
        verify_ms=1,
        label="unknown",
        supported=False,
        incomplete=None,
        complex=False,
        unreliable=True,
    )
    m = aggregate([row])["comparisons"]["all"]["E"]
    assert (
        m["workload"] == [1, 1] and m["risk"] == [None, 0] and m["recall"] == [None, 0]
    )


def test_slot_balance_and_freeze() -> None:
    trials = schedules()
    assert (
        trials
        == obj(Path("docs/research/phase6-assignments.json").read_bytes())["slots"]
    )
    assert len({r["source"] for r in design()}) == 36
    for rows in trials.values():
        assert len({r["task"] for r in rows}) == 36
        assert rows[0]["condition"] != rows[18]["condition"]
        for c in ("baseline", "assisted"):
            assert (
                sum(r["cohort"] == "natural" and r["condition"] == c for r in rows)
                == 12
            )
    for j in range(36):
        first = [
            next(r for r in trials[f"P{i:02}"] if r["task"] == f"T{j:02}")
            for i in range(1, 5)
        ]
        assert len({(r["order"] > 18, r["condition"]) for r in first}) == 4


def simulated() -> Record:
    events = []
    for slot, items in list(schedules().items())[:2]:
        for r in items:
            t = r["order"] * 1000
            events.append(
                dict(
                    slot=slot,
                    task=r["task"],
                    order=r["order"],
                    condition=r["condition"],
                    simulation=True,
                    start_ms=t,
                    end_ms=t + 700,
                    paused_ms=100,
                    active_ms=300,
                    interruptions=1,
                    edits=1,
                    validations=1,
                    inspections=1,
                    outcome="confirmed",
                    original=False,
                    final=True,
                    critical_remaining=False,
                    localized=True,
                )
            )
    return dict(slots=["P01", "P02"], events=events, simulation=True)


def test_paired_cost_and_attrition() -> None:
    data = simulated()
    assert analysis(data, True)["results"]["natural"]["conditional_interval"] == [0, 0]
    task = next(r for r in schedules()["P01"] if r["cohort"] == "natural")
    row = data["events"][task["order"] - 1]
    row.update(outcome="abandoned", final=None, critical_remaining=None)
    m = analysis(data, True)["results"]["natural"]
    assert m["people"]["P01"][task["condition"]]["ms_per_correct"] == 7200 / 11
    data["events"].remove(row)
    result = analysis(data, True)
    assert result["results"]["natural"]["pairs"] == 1
    assert result["results"]["synthetic"]["pairs"] == 2
    assert obj(encode(result)) == result


def test_event_rejection() -> None:
    with pytest.raises(ValueError):
        analysis(simulated(), False)
    for patch in [
        dict(simulation=False),
        dict(active_ms=601),
        dict(name="PII"),
        dict(task="practice"),
        dict(start_ms=-1),
        dict(outcome="deferred"),
    ]:
        data = simulated()
        data["events"][0].update(patch)
        with pytest.raises(ValueError):
            analysis(data, True)
    data = simulated()
    data["events"].append(data["events"][0])
    with pytest.raises(ValueError):
        analysis(data, True)


def test_navigation_and_exclusive_output(tmp_path: Path) -> None:
    out = tmp_path / "at"
    build(out)
    for kind in ["display", "inline"]:
        s = (out / (kind + ".html")).read_text()
        assert s.count("<math ") == 11 and "<mroot" in s and "<mtable" in s
        assert "<script" not in s
    with pytest.raises(FileExistsError):
        build(out)
