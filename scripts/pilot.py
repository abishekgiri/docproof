"""Phase 6A offline assignment, event validation and paired analysis. No recruitment."""

import random
import re
import sys
from collections import defaultdict
from pathlib import Path
from statistics import median

from docproof.cli import publish
from docproof.math_evidence import encode
from docproof.review_store import obj
from docproof.source_region import Record, require
from scripts.review_study import design

SEED = 62026
ARMS = ("baseline", "assisted")
OUTCOMES = {"confirmed", "deferred", "unresolved", "abandoned", "failure", "timeout"}
COUNTS = {"edits", "inspections", "validations", "interruptions"}
TIMES = {"start_ms", "end_ms", "active_ms", "paused_ms"}
LABELS = {"original", "final", "critical_remaining", "localized"}
KEYS = (
    {"slot", "task", "order", "condition", "outcome", "simulation"}
    | COUNTS
    | TIMES
    | LABELS
)


def schedules() -> Record:
    tasks = design()
    require(len({t["source"] for t in tasks}) == len(tasks), "Duplicate source")
    rng = random.Random(SEED)
    out: Record = {}
    for block in range(3):
        sequences = list(range(4))
        rng.shuffle(sequences)
        for i, seq in enumerate(sequences):
            trials = []
            for period in range(2):
                arm = period ^ (seq // 2)
                condition = ARMS[period ^ (seq % 2)]
                batch = [
                    dict(
                        task=f"T{j:02}",
                        condition=condition,
                        cohort=t["cohort"],
                        arm=arm,
                    )
                    for j, t in enumerate(tasks)
                    if t["arm"] == arm
                ]
                rng.shuffle(batch)
                trials.extend(batch)
            out[f"P{4 * block + i + 1:02}"] = [
                dict(t, order=j + 1) for j, t in enumerate(trials)
            ]
    return out


def validate(e: Record, slot: Record, simulation: bool) -> None:
    require(set(e) == KEYS and e["simulation"] is simulation, "Schema or mixed mode")
    require(
        all(e[k] == slot[k] for k in ("task", "order", "condition"))
        and type(e["order"]) is int,
        "Assignment",
    )
    require(e["outcome"] in OUTCOMES, "Outcome")
    require(
        all(type(e[k]) is int and 0 <= e[k] <= 86400000 for k in COUNTS | TIMES),
        "Bounds",
    )
    elapsed = e["end_ms"] - e["start_ms"] - e["paused_ms"]
    require(0 <= e["active_ms"] <= elapsed and elapsed > 0, "Duration")
    require(all(e[k] is None or type(e[k]) is bool for k in LABELS), "Labels")
    require(
        e["outcome"] == "confirmed"
        or (e["final"] is None and e["critical_remaining"] is None),
        "No final",
    )
    require(e["critical_remaining"] is not True or e["final"] is False, "Critical")


def summarize(rows: list[Record], n: int) -> Record:
    correct = sum(r["final"] is True for r in rows)
    active = sum(r["active_ms"] for r in rows)
    elapsed = [r["end_ms"] - r["start_ms"] - r["paused_ms"] for r in rows]
    controls = [r for r in rows if r["original"] is True]
    errors = [r for r in rows if r["original"] is False]
    return dict(
        assigned=n,
        missing=n - len(rows),
        correct=correct,
        unknown_final=sum(
            r["outcome"] == "confirmed" and r["final"] is None for r in rows
        ),
        outcomes={k: sum(r["outcome"] == k for r in rows) for k in sorted(OUTCOMES)},
        critical=sum(r["critical_remaining"] is True for r in rows),
        critical_unknown=sum(
            r["final"] is False and r["critical_remaining"] is None for r in rows
        ),
        false_corrections=[sum(r["final"] is False for r in controls), len(controls)],
        located=[sum(r["localized"] is True for r in errors), len(errors)],
        totals={k: sum(r[k] for r in rows) for k in sorted(COUNTS)},
        elapsed_ms=sum(elapsed),
        active_ms=active,
        median_elapsed_ms=median(elapsed) if rows else None,
        ms_per_correct=sum(elapsed) / correct if correct and len(rows) == n else None,
        active_per_correct=active / correct if correct and len(rows) == n else None,
    )


def analysis(data: Record, simulation: bool) -> Record:
    require(
        set(data) == {"slots", "events", "simulation"}
        and data["simulation"] is simulation,
        "Mode",
    )
    slots = data["slots"]
    schedule = schedules()
    require(
        isinstance(slots, list)
        and 0 < len(slots) <= 12
        and len(set(slots)) == len(slots)
        and all(re.fullmatch("P[0-9]{2}", s) and s in schedule for s in slots),
        "Slots",
    )
    events = data["events"]
    require(isinstance(events, list) and len(events) <= 36 * len(slots), "Event count")
    grouped: dict[tuple[str, str, str], list[Record]] = defaultdict(list)
    seen = set()
    for e in events:
        require(
            e["slot"] in slots and type(e["order"]) is int and 1 <= e["order"] <= 36,
            "Order",
        )
        k = (e["slot"], e["order"])
        require(k not in seen, "Duplicate")
        seen.add(k)
        item = schedule[e["slot"]][e["order"] - 1]
        validate(e, item, simulation)
        grouped[e["slot"], item["cohort"], item["condition"]].append(e)
    result: Record = {}
    for cohort, n in [("natural", 12), ("synthetic", 6)]:
        people = {}
        deltas = []
        for person in slots:
            a, b = [summarize(grouped[person, cohort, c], n) for c in ARMS]
            x, y = a["ms_per_correct"], b["ms_per_correct"]
            delta = 1 - y / x if x and y else None
            if delta is not None:
                deltas.append(delta)
            people[person] = dict(baseline=a, assisted=b, reduction=delta)
        rng = random.Random(SEED)
        samples = (
            sorted(median(rng.choices(deltas, k=len(deltas))) for _ in range(2000))
            if len(deltas) > 1
            else []
        )
        result[cohort] = dict(
            people=people,
            pairs=len(deltas),
            median=median(deltas) if deltas else None,
            conditional_interval=[samples[49], samples[1949]] if samples else None,
        )
    return dict(simulation=simulation, results=result)


if __name__ == "__main__":
    if len(sys.argv) == 2:
        publish(Path(sys.argv[1]), encode(dict(seed=SEED, slots=schedules())))
    else:
        require(sys.argv[1] in ("simulation", "study"), "Mode")
        p = Path(sys.argv[2])
        require(p.stat().st_size <= 1000000, "Input size")
        publish(
            Path(sys.argv[3]),
            encode(analysis(obj(p.read_bytes()), sys.argv[1] == "simulation")),
        )
