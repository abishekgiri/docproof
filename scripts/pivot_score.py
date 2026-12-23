"""Join provisionally labeled rows after local decisions are persisted."""

import json
import random
from collections import Counter
from pathlib import Path
from statistics import median

from scripts.external_eval import ROOT, check, dataset
from scripts.external_score import references
from scripts.pivot_audit import Row, detect, read, split
from scripts.pivot_detect import OUT


def counts(rows: list[Row], method: str) -> Counter[str]:
    return Counter(
        ("good" if r["correct"] else "bad") + r["actions"][method] for r in rows
    )


def measures(c: Counter[str]) -> dict[str, tuple[int, int]]:
    alerts = c["goodW"] + c["badW"]
    accepts = c["goodA"] + c["badA"]
    bad = c["badW"] + c["badA"] + c["badR"]
    return dict(
        recall=(c["badW"], bad),
        precision=(c["badW"], alerts),
        false_warning=(c["goodW"], c.total() - bad),
        coverage=(accepts, c.total()),
        incorrect_accept=(c["badA"], bad),
        risk=(c["badA"], accepts),
        abstention=(c["goodR"] + c["badR"], c.total()),
    )


def metrics(rows: list[Row], boots: bool) -> Row:
    result: Row = {}
    docs = sorted({r["doc"] for r in rows})
    for m in ("accept", "abstain", "E", "B", "orphan", "visual", "combined"):
        rng = random.Random(61)
        groups = [counts([r for r in rows if r["doc"] == doc], m) for doc in docs]
        intervals: dict[str, list[float]] = {k: [] for k in measures(Counter())}
        if boots:
            for _ in range(1000):
                c: Counter[str] = Counter()
                for group in rng.choices(groups, k=len(groups)):
                    c.update(group)
                for key, (a, b) in measures(c).items():
                    if b:
                        intervals[key].append(a / b)
        result[m] = {}
        for k, (a, b) in measures(counts(rows, m)).items():
            v = sorted(intervals[k])
            result[m][k] = dict(num=a, den=b, value=a / b if b else None)
            if boots:
                result[m][k].update(
                    valid=len(v),
                    ci=[v[round(q * (len(v) - 1))] for q in (0.025, 0.975)]
                    if v
                    else None,
                )
    return result


def score() -> None:
    data = dataset()
    refs = references(data, ROOT / "refs.json")
    master = read(Path("docs/research/phase6a-results.json"))
    d = read(OUT / "blind.json")
    regions = {i["id"]: i for page in data["pages"] for i in page["regions"]}
    rows = []
    for r in master["rows"]:
        check(ROOT / "replica" / r["page"] / r["job"] / "report.json", r["report"])
        if r["group"] != "A":
            continue
        key = r["tag"]
        assert key[1:] in refs
        box = regions[int(key[1:])]
        row = d["cases"][key]
        row.update(
            {
                k: r[k]
                for k in (
                    "label",
                    "page",
                    "critical",
                    "correct",
                    "success",
                    "parse",
                    "supported",
                    "valid",
                    "prediction",
                    "verify_ms",
                    "report",
                )
            }
        )
        row.update(
            tag=key,
            doc=r["page"].split("-")[0],
            split=split(r["page"]),
            category="display" if box["display"] else "inline",
            complex=box["complex"],
            uncertain=box["uncertain"],
        )
        if r["success"] and r["correct"] is not None:
            assert r["correct"] != r["critical"]
            rows.append(row)
    assert len(rows) == 166 and len(d["cases"]) == 177
    d["detection"] = detect()
    scores = {}
    for name in ("all", "dev", "test"):
        group = [r for r in rows if name in ("all", r["split"])]
        scores[name] = metrics(group, True)
        for cat in (
            "inline",
            "display",
            "complex",
            "simple",
            "converted",
            "unconverted",
            "format",
            "faithful",
        ):
            scores[name + "/" + cat] = metrics(
                [
                    r
                    for r in group
                    if cat
                    in (
                        r["category"],
                        "complex" if r["complex"] else "simple",
                        "converted" if r["alignment"] else "unconverted",
                        r["label"],
                    )
                ],
                False,
            )
    d.update(
        schema="pivot-1",
        scores=scores,
        annotation="agent",
        median_python_ms=median(r["python_ms"] for r in d["cases"].values()),
    )
    with (OUT / "results.json").open("x") as f:
        json.dump(d, f, indent=2, allow_nan=False)


if __name__ == "__main__":
    score()
