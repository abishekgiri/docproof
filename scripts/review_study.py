"""Prepare study tasks and score adjudicated trials."""

import json
import random
import sys
from pathlib import Path
from statistics import mean, median

from docproof.math_evidence import encode
from docproof.review_store import CONFIRMED, history, package, prepare
from docproof.source_region import Record, require
from scripts.review_demo import load, put


def design() -> list[Record]:
    rows = load(Path("docs/research/phase4-results.json"))["rows"]
    pairs = [
        ("register-1", "grid-4"),
        ("quadrature-7", "chains-7"),
        ("lab-4", "rational-3"),
        ("switching-3", "switching-2"),
        ("lecture-5", "errata-4"),
        ("rational-1", "rational-2"),
        (6, 15),
        (14, 56),
        (18, 19),
        (23, 20),
        (27, 29),
        (38, 39),
        (0, 1),
        (2, 3),
        (24, 25),
        (36, 37),
        (42, 43),
        (46, 47),
    ]
    rng = random.Random(508)
    items = []
    for i, pair in enumerate(pairs):
        group = "B" if i < 6 else "ocr" if i < 12 else "mutation"
        swap = rng.randrange(2)
        for j, source in enumerate(pair):
            r = next(x for x in rows if x["source"] == source and x["group"] == group)
            items.append(
                dict(
                    tag=r["tag"],
                    source=source,
                    kind=r["kind"],
                    cohort="synthetic" if group == "mutation" else "natural",
                    pair=i,
                    arm=j ^ swap,
                )
            )
    rng.shuffle(items)
    return items


def schedule(tasks: list[Record], reverse: bool) -> list[Record]:
    return [
        dict(
            task=f"T{i:02}",
            condition="assisted" if r["arm"] ^ int(reverse) else "baseline",
        )
        for i, r in (reversed(list(enumerate(tasks))) if reverse else enumerate(tasks))
    ]


def setup(out: Path) -> None:
    out.mkdir(parents=True)
    tasks = design()
    for i, r in enumerate(tasks):
        root = Path("outputs/phase4")
        job = root / "inputs" / r["tag"]
        plan = out / "plans" / f"T{i:02}"
        plan.mkdir(parents=True)
        rec = load(job / "receipt.json")
        item = put(
            plan,
            "trial",
            "inline" if r["kind"] in ("algebra", "line", "script") else "display",
            rec,
            (job / "crop.png").read_bytes(),
            (root / "recheck" / (r["tag"] + ".json")).read_bytes(),
        )
        (plan / "index.json").write_bytes(
            encode(
                dict(
                    schema="plan-1",
                    title="Transcription task",
                    origin="Research trial",
                    document=rec["region"]["document"],
                    items=[item],
                    gaps=["Selected trial only. Other content outside this task."],
                )
            )
        )
        prepare(job / "source.pdf", plan, out / f"T{i:02}")
    for order in (0, 1):
        (out / f"order{order}.json").write_bytes(encode(schedule(tasks, bool(order))))
    (out / "facilitator.json").write_bytes(encode(tasks))


def metrics(rows: list[Record]) -> Record:
    finished = [r for r in rows if r["state"] in CONFIRMED]
    timed = [r["active_ms"] for r in rows if r["active_ms"] is not None]
    total = sum(timed)
    correct = sum(r["final"] is True for r in finished)
    known = sum(r["final"] is not None for r in finished)
    errors = [r for r in rows if r["original"] is False]
    controls = [r for r in rows if r["original"] is True]
    critical = [r for r in errors if r["critical"]]

    def rate(a: int, b: int) -> list[int | None]:
        return [a if b else None, b]

    n = len(rows)
    deferred = sum(r["state"] == "DEFERRED" for r in rows)
    return dict(
        assigned=n,
        reviewed=sum(r["state"] != "NOT_REVIEWED" for r in rows),
        correct=correct,
        incorrect=known - correct,
        unscored=len(finished) - known,
        corrected=sum(r["final"] is True for r in errors),
        missed=sum(r["final"] is False for r in errors),
        critical_detection=rate(
            sum(r["detected"] is True for r in critical), len(critical)
        ),
        critical_accepted=sum(r["final"] is False for r in critical),
        false_correction=rate(
            sum(r["changed"] and r["final"] is False for r in controls), len(controls)
        ),
        final_correct=rate(correct, n),
        judged_correct=rate(correct, known),
        completion=rate(len(finished), n),
        deferred=rate(deferred, n),
        unresolved=sum(r["state"] == "UNRESOLVED" for r in rows),
        abandoned=n
        - len(finished)
        - deferred
        - sum(r["state"] == "UNRESOLVED" for r in rows),
        inspections=sum(r["inspections"] for r in rows),
        edits=sum(r["edits"] for r in rows),
        timed=len(timed),
        active_ms=total if timed else None,
        elapsed_ms=sum(r["elapsed_ms"] or 0 for r in rows) if timed else None,
        median_ms=median(timed) if timed else None,
        mean_ms=mean(timed) if timed else None,
        ms_per_correct=total / correct if correct and len(timed) == n else None,
    )


def score(root: Path, order: str, judgments: Path) -> Record:
    labels = load(judgments)
    tasks = json.loads((root / "facilitator.json").read_bytes())
    groups: dict[str, list[Record]] = {}
    for slot in schedule(tasks, order == "1"):
        key = slot["task"]
        cohort = tasks[int(key[1:])]["cohort"]
        path = root / key / "manifest.json"
        deck = package(path)
        log = history(path, deck)
        require(
            not deck["simulation"]
            and all(e["condition"] == slot["condition"] for e in log),
            "Wrong study condition",
        )
        last = log[-1] if log else {}
        state = last.get("status", "NOT_REVIEWED")
        row = labels[key]
        require(
            all(
                row[k] is None or type(row[k]) is bool
                for k in ("original", "critical", "final", "detected")
            ),
            "Labels",
        )
        require(state in CONFIRMED or row["final"] is None, "No final decision")
        timing = {
            k: sum(e["metrics"][k] for e in log)
            if log or k in ("edits", "inspections")
            else None
            for k in ("edits", "inspections", "active_ms", "elapsed_ms")
        }
        groups.setdefault(cohort + "_" + slot["condition"], []).append(
            dict(
                row,
                state=state,
                changed=bool(last and last["raw"] != last["original"]),
                **timing,
            )
        )
    return {k: metrics(v) for k, v in groups.items()}


if __name__ == "__main__":
    if len(sys.argv) == 2:
        setup(Path(sys.argv[1]))
    else:
        require(sys.argv[2] in ("0", "1"), "Schedule")
        print(
            json.dumps(
                score(Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3])), indent=2
            )
        )
