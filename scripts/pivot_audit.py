"""Geometric attribution and frozen verifier routing on the external pages."""

import json
import math
import random
from collections import Counter
from functools import cache
from pathlib import Path
from typing import Any

from docproof.math_evaluation import area, intersection, iou
from scripts.assignment import assign
from scripts.evaluate_math import contains
from scripts.external_eval import ROOT, dataset
from scripts.pivot_detect import OUT

Row = dict[str, Any]


def read(path: Path) -> Any:
    return json.loads(path.read_bytes())


def split(key: str) -> str:
    return "dev" if key.split("-")[0] in {"1", "2", "3", "10"} else "test"


def gate(r: Row) -> Row:
    c = r["checks"]
    s = r["source"]
    v = c["inventory"]["evidence"]
    cause = (
        "syntax"
        if c["syntax"]["status"] != "SATISFIED"
        else "empty"
        if not c["quality"]["evidence"]["indices"]
        else "quality"
        if s["issues"]
        else "boundary"
        if s["boundary"]
        else "scope"
        if c["scope"]["status"] != "SATISFIED"
        else "relations"
    )
    return dict(
        gate=cause,
        decision=r["decision"],
        syntax=c["syntax"]["reason"],
        issues=s["issues"],
        boundary=s["boundary"],
        plan=c["spatial"]["evidence"]["plan"]["kind"],
        inventory=c["inventory"]["status"],
        missing=sum(v["missing"].values()),
        extra=sum(v["extra"].values()),
    )


def detect() -> Row:
    allrows = []
    residuals: list[float] = []
    misses = []
    gates = []
    for timing in read(OUT / "detectors/times.json"):
        key, name = timing["page"], timing["name"]
        p = next(p for p in dataset_cache() if p["id"] == key)
        data = read(OUT / "detectors" / (key + "-" + name) / "loc.json")
        items = data["pages"][0]["candidates"]
        folder = ROOT / "replica" / key
        if name == "combined-v2":
            assert items == read(folder / "loc.json")["pages"][0]["candidates"]
            meta = data["document"]["pages"][0]
            assert meta["rotation_clockwise"] == 0
            _, _, w, h = meta["visible_box"]
            for item in items:
                x, y, u, v = item["box"]
                device = (
                    x * math.ceil(2 * w) / w,
                    (h - v) * math.ceil(2 * h) / h,
                    u * math.ceil(2 * w) / w,
                    (h - y) * math.ceil(2 * h) / h,
                )
                residuals.extend(
                    abs(a - b) for a, b in zip(device, detected(item), strict=True)
                )
        for category in ("all", "INLINE", "DISPLAY"):
            candidates = [i for i in items if category in ("all", i["kind"])]
            refs = [
                i
                for i in p["regions"]
                if category in ("all", "DISPLAY" if i["display"] else "INLINE")
            ]
            pred: list[tuple[float, float, float, float]] = [
                detected(i) for i in candidates
            ]
            boxes = [tuple(i["pixels"]) for i in refs]
            pairs = assign(pred, boxes, 0.5)
            allrows.append(
                dict(
                    **timing,
                    category=category,
                    n=len(boxes),
                    m=len(pred),
                    tp=len(pairs),
                    lo=len(assign(pred, boxes, 0.25)),
                    hi=len(assign(pred, boxes, 0.75)),
                    overlap=sum(iou(pred[i], boxes[j]) for i, j in pairs.items()),
                    complete=sum(
                        contains(tuple(candidates[i]["crop"]["pixels"]), boxes[j])
                        for i, j in pairs.items()
                    ),
                )
            )
            if category != "all" or name != "combined-v2":
                continue
            for i, item in enumerate(items):
                r = read(folder / ("B" + item["id"]) / "report.json")
                gates.append(
                    dict(
                        page=key,
                        job="B" + item["id"],
                        ref=refs[pairs[i]]["id"] if i in pairs else None,
                        **gate(r),
                    )
                )
            for j, b in enumerate(boxes):
                best = max(
                    range(len(pred)), key=lambda i: iou(pred[i], b), default=None
                )
                idx = next((i for i, v in pairs.items() if v == j), best)
                score = cover = purity = 0.0
                kind = job = None
                spans = 0
                delta = None
                if idx is not None:
                    a = pred[idx]
                    score = iou(a, b)
                    cover = intersection(a, b) / area(b)
                    purity = intersection(a, b) / area(a)
                    spans = sum(intersection(a, x) >= 0.5 * area(x) for x in boxes)
                    kind = items[idx]["kind"]
                    job = items[idx]["id"]
                    delta = [a[h] - b[h] for h in range(4)]
                cause = (
                    "matched"
                    if j in pairs.values()
                    else "none"
                    if score == 0
                    else "competition"
                    if score >= 0.5
                    else "merged"
                    if spans > 1
                    else "fragment"
                    if purity >= 0.75
                    else "oversize"
                    if cover >= 0.75
                    else "offset"
                )
                misses.append(
                    dict(
                        page=key,
                        id=refs[j]["id"],
                        display=refs[j]["display"],
                        uncertain=refs[j]["uncertain"],
                        cause=cause,
                        job=job if score else None,
                        kind=kind if score else None,
                        iou=score,
                        coverage=cover,
                        purity=purity,
                        delta=delta if score else None,
                    )
                )
    summary = {}
    for part in ("all", "test", "dev"):
        for detector in ("baseline", "combined", "combined-v2"):
            for cat in ("all", "INLINE", "DISPLAY"):
                rows = [
                    r
                    for r in allrows
                    if r["category"] == cat
                    and r["name"] == detector
                    and part in ("all", split(r["page"]))
                ]
                t = Counter(
                    {
                        k: sum(r[k] for r in rows)
                        for k in (
                            "n",
                            "m",
                            "tp",
                            "lo",
                            "hi",
                            "complete",
                            "overlap",
                            "seconds",
                        )
                    }
                )
                n, m, h = t["n"], t["m"], t["tp"]
                summary["/".join((part, detector, cat))] = dict(
                    **t,
                    intervals=intervals(rows) if cat == "all" else None,
                    precision=h / m if m else None,
                    recall=h / n if n else None,
                    f1=2 * h / (n + m) if n + m else None,
                    mean_iou=t["overlap"] / h if h else None,
                )
    return dict(
        max_edge_residual=max(residuals),
        summary=summary,
        pages=allrows,
        regions=misses,
        automatic=gates,
    )


@cache
def dataset_cache() -> list[Row]:
    return list(dataset()["pages"])


def detected(item: Row) -> tuple[int, int, int, int]:
    c = item["crop"]
    if "pixels" not in c:
        return (0, 0, 0, 0)
    a, b, x, y = c["pixels"]
    if "detected_pixels" in c:
        return tuple(c["detected_pixels"])
    assert a > 0 and b > 0 and "page edge" not in item["warnings"]
    return a + 10, b + 10, x - 10, y - 10


def intervals(rows: list[Row]) -> Row:
    rng = random.Random(61)
    docs = sorted({r["page"].split("-")[0] for r in rows})
    groups = [[r for r in rows if r["page"].split("-")[0] == doc] for doc in docs]
    v: dict[str, list[float]] = {
        k: [] for k in ("precision", "recall", "f1", "iou", "containment")
    }
    for _ in range(1000):
        sample = [r for group in rng.choices(groups, k=len(groups)) for r in group]
        n, m, h, over, complete = [
            sum(r[k] for r in sample) for k in ("n", "m", "tp", "overlap", "complete")
        ]
        for key, (a, b) in zip(
            v, [(h, m), (h, n), (2 * h, n + m), (over, h), (complete, h)], strict=True
        ):
            if b:
                v[key].append(a / b)
    return {
        k: dict(
            valid=len(vals),
            ci=[sorted(vals)[round(q * (len(vals) - 1))] for q in (0.025, 0.975)]
            if vals
            else None,
        )
        for k, vals in v.items()
    }
