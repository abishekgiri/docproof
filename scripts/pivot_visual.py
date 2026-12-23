"""Offline comparison. Never open references or judgments here."""

import json
import math
import resource
import time
from pathlib import Path
from statistics import mean

from PIL import Image, ImageChops, ImageFilter

from scripts.external_eval import ROOT, check
from scripts.pivot_audit import Row, gate, read
from scripts.pivot_detect import OUT
from scripts.pivot_prepare import PROBES

Point = tuple[str, float, float]


def mask(p: Path) -> tuple[Image.Image, float, tuple[int, int, int, int]]:
    with Image.open(p) as image:
        ink = image.convert("L").point([255 if i < 190 else 0 for i in range(256)])
    box = ink.getbbox()
    assert box
    ink = ink.crop(box)
    return (
        ink.resize((64, 32), Image.Resampling.BOX).point(
            [255 if i >= 64 else 0 for i in range(256)]
        ),
        ink.width / ink.height,
        box,
    )


def fraction(a: Image.Image, b: Image.Image) -> float:
    return ImageChops.subtract(a, b.filter(ImageFilter.MaxFilter(3))).histogram()[
        255
    ] / max(1, a.histogram()[255])


def compare(path: Path, r: Row, name: str, render: Row) -> Row:
    a, ar, _ = mask(path / "crop.png")
    b, br, (left, t, right, bottom) = mask(OUT / "render" / (name + ".png"))
    d = 0.375 * (fraction(a, b) + fraction(b, a)) + 0.25 * min(
        1, abs(math.log(ar / br))
    )
    x, y, u, v = r["source"]["box"]
    source: list[Point] = []
    for o in r["source"]["observations"]:
        if o["membership"] in ("inside", "partial"):
            i, j, k, h = o["native"]["box"]
            source.append(
                (o["symbol"], ((i + k) / 2 - x) / (u - x), (v - (j + h) / 2) / (v - y))
            )
    n = len(source)
    distances = []
    extra = 0
    blocks = []
    for tag, value, i, j, w, h in render["boxes"]:
        if tag not in ("mo", "mi", "mn"):
            blocks.append(tag)
            continue
        for pos, char in enumerate(value.replace("-", "−")):
            px = (i + w * (pos + 0.5) / len(value) - left) / (right - left)
            py = (j + h / 2 - t) / (bottom - t)
            match = min(
                (
                    (math.hypot(px - sx, py - sy), idx)
                    for idx, (s, sx, sy) in enumerate(source)
                    if s == char
                ),
                default=None,
            )
            if match:
                distances.append(match[0])
                source.pop(match[1])
            else:
                extra += 1
    shift = mean(distances) if distances else 1.0
    bad = bool(source or extra or shift > 0.20)
    visual = "W" if d > 0.42 else "A" if d < 0.22 else "R"
    safe = not (r["source"]["issues"] or r["source"]["boundary"])
    combined = (
        "W"
        if n and visual == "W" and bad
        else "A"
        if n and visual == "A" and not bad and shift < 0.1 and safe
        else "R"
    )
    return dict(
        distance=d,
        shift=shift,
        glyphs=n,
        missing=len(source),
        extra=extra,
        blocks=blocks,
        visual=visual,
        combined=combined,
        render_ms=render["ms"],
    )


def run() -> None:
    browser = read(OUT / "render/boxes.json")
    renders = browser["cases"]
    cases = {}
    probes = {}
    for p in sorted((ROOT / "replica").glob("*/A*/report.json")):
        start = time.perf_counter()
        r = read(p)
        key = p.parent.name
        rec = r["receipt"]["recognition"]
        check(p.parent / "crop.png", rec["input_sha256"])
        orphan = rec["raw"].lstrip().startswith(("^", "_"))
        info = compare(p.parent, r, key, renders[key]) if key in renders else {}
        actions = dict(
            accept="A",
            abstain="R",
            orphan="W" if orphan else "R",
            visual=info.get("visual", "R"),
            combined="W" if orphan else info.get("combined", "R"),
        )
        for method in ("B", "E"):
            actions[method] = {
                "CHECKS_SATISFIED_WITHIN_SCOPE": "A",
                "MISMATCH_DETECTED": "W",
            }.get(r["methods"][method], "R")
        cases[key] = dict(
            **gate(r),
            alignment=info,
            actions=actions,
            python_ms=(time.perf_counter() - start) * 1000,
        )
        if int(key[1:]) in PROBES:
            name = PROBES[int(key[1:])][0]
            for alt in (name, name + "short"):
                if alt in renders:
                    probes[alt] = dict(
                        base=key, **compare(p.parent, r, alt, renders[alt])
                    )
    with (OUT / "blind.json").open("x") as f:
        json.dump(
            dict(
                cases=cases,
                probes=probes,
                chrome=browser["version"],
                peak_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
            ),
            f,
        )


if __name__ == "__main__":
    run()
