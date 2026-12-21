"""Separate blinded execution from label joins. Only use frozen local research data."""

import json
import random
import sys
from collections import Counter
from pathlib import Path
from statistics import median

from PIL import Image, ImageDraw

from docproof.math_evidence import encode
from docproof.source_region import Record
from docproof.verification import BAD, FAILED, PASS, REVIEW, UNSUPPORTED
from docproof.verify import run

METHODS = ("A", "B", "C", "D", "E", "strict", "all_review")


def load(path: Path) -> Record:
    d: Record = json.loads(path.read_bytes())
    return d


def overlay(report: Record, crop: Path, target: Path) -> None:
    if "source" not in report:
        return
    source = report["source"]
    x, _, _, y = source["box"]
    offset = report["receipt"]["region"]["border"]
    with Image.open(crop) as image:
        panel = image.convert("RGB")
    draw = ImageDraw.Draw(panel)
    suspect = report["checks"]["inventory"]["evidence"]["missing"]
    for item in source["observations"]:
        box = item["native"]["box"]
        if not box or item["membership"] == "spacing":
            continue
        a, b, c, d = box
        color = (
            "red"
            if item["symbol"] in suspect
            else (
                "orange" if item["issues"] or item["membership"] != "inside" else "blue"
            )
        )
        draw.rectangle(
            (
                offset + 2 * (a - x),
                offset + 2 * (y - d),
                offset + 2 * (c - x),
                offset + 2 * (y - b),
            ),
            outline=color,
        )
    panel.save(target)


def decide(root: Path, out: Path) -> None:
    out.mkdir(parents=True)
    times = {}
    for tag, pin in load(root / "jobs.json").items():
        folder = root / tag
        report, t = run(
            folder / "source.pdf", folder / "receipt.json", folder / "crop.png", pin
        )
        data = encode(report)
        (out / f"{tag}.json").write_bytes(data)
        times[tag] = dict(t, bytes=len(data))
        overlay(report, folder / "crop.png", out / f"{tag}.png")
    (out / "measurements.json").write_bytes(encode(times))


def metrics(rows: list[Record], method: str) -> Record:
    decisions = Counter(r["methods"][method] for r in rows)
    pos = [r for r in rows if r["correct"] is False]
    neg = [r for r in rows if r["correct"] is True]

    def count(group: list[Record], status: str) -> int:
        return sum(r["methods"][method] == status for r in group)

    def pair(a: int, b: int) -> list[int | None]:
        return [a if b else None, b]

    tp, fp = count(pos, BAD), count(neg, BAD)
    miss, correct = count(pos, PASS), count(neg, PASS)
    critical = [r for r in pos if r["group"] == "mutation" or r.get("critical")]
    return dict(
        n=len(rows),
        decisions={k: decisions[k] for k in (PASS, BAD, REVIEW, UNSUPPORTED, FAILED)},
        recall=pair(tp, len(pos)),
        intercept=pair(len(pos) - miss, len(pos)),
        precision=pair(tp, tp + fp),
        false_mismatch=pair(fp, len(neg)),
        false_accept=pair(miss, len(pos)),
        risk=pair(miss, miss + correct),
        coverage=pair(decisions[PASS], len(rows)),
        correct_accept=pair(correct, len(neg)),
        workload=pair(len(rows) - decisions[PASS], len(rows)),
        critical_detection=pair(count(critical, BAD), len(critical)),
        critical_intercept=pair(len(critical) - count(critical, PASS), len(critical)),
    )


def intervals(rows: list[Record]) -> Record:
    rng = random.Random(481)
    units = sorted({r["family"] for r in rows})
    samples: dict[str, list[float]] = {}
    for _ in range(1000):
        draw = [
            r
            for f in rng.choices(units, k=len(units))
            for r in rows
            if r["family"] == f
        ]
        for k, v in metrics(draw, "E").items():
            if isinstance(v, list) and v[1]:
                samples.setdefault(k, []).append(v[0] / v[1])
    return {
        k: [sorted(v)[int(0.025 * len(v))], sorted(v)[int(0.975 * len(v))]]
        for k, v in samples.items()
    }


def score(root: Path, out: Path) -> None:
    labels = load(root / "labels.json")
    assert all((out / f"{tag}.json").exists() for tag in labels)
    archive = load(Path("docs/research/phase2b-results.json"))
    old = {(r["id"], r["condition"]): r for r in archive["rows"]}
    rows: list[Record] = []
    for tag, label in labels.items():
        r = load(out / f"{tag}.json")
        status = {k: c["status"] for k, c in r["checks"].items()}
        if r["decision"] == PASS:
            assert not r["unresolved"]
        rows.append(
            dict(
                label,
                tag=tag,
                methods=r["methods"],
                checks=status,
                critical=old.get((label["source"], label["group"]), {})
                .get("review", {})
                .get("critical"),
                raw=load(root / tag / "receipt.json")["recognition"]["raw"],
            )
        )
    groups: dict[str, list[Record]] = {}
    for condition in ("A", "B"):
        groups[condition] = [r for r in rows if r["group"] == condition]
    groups["B_pipeline"] = groups["B"] + [
        dict(
            source=key, group=cond, correct=None, methods=dict.fromkeys(METHODS, REVIEW)
        )
        for (key, cond), r in old.items()
        if "raw" not in r and cond == "B"
    ]
    for split in ("dev", "final"):
        fresh = [
            r for r in rows if r["split"] == split and r["group"] not in ("A", "B")
        ]
        for group in ("control", "format", "mutation", "ocr"):
            groups[f"{split}_{group}"] = [r for r in fresh if r["group"] == group]
        synthetic = [r for r in fresh if r["group"] != "ocr"]
        groups[split + "_synthetic"] = synthetic
        groups[split + "_supported"] = [r for r in synthetic if r["supported"]]
        groups[split + "_complex"] = [r for r in synthetic if not r["supported"]]
    groups["unreliable"] = [
        r for r in groups["final_synthetic"] if r["family"] == "adversity"
    ]
    groups["unsupported_notation"] = [
        r for r in rows if r["checks"].get("syntax") == "UNSUPPORTED"
    ]
    result = dict(
        schema="experiment-4.1",
        rows=rows,
        missing=[r["id"] for r in old.values() if "raw" not in r],
        metrics={
            k: {m: metrics(group, m) for m in METHODS} for k, group in groups.items()
        },
        supported_family_intervals=intervals(groups["final_supported"]),
    )
    with (out / "results.json").open("xb") as f:
        f.write(encode(result))
    measures = list(load(out / "measurements.json").values())
    print({k: median(r[k] for r in measures if k in r) for k in measures[0]})
    print("maxrss", max(r.get("maxrss", 0) for r in measures))
    print("availability", Counter(r["checks"].get("quality") for r in rows))


if __name__ == "__main__":
    {"decide": decide, "score": score}[sys.argv[1]](
        Path(sys.argv[2]), Path(sys.argv[3])
    )
