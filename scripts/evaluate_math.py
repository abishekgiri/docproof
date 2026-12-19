"""Evaluate frozen authored documents via the installed CLI."""

import json
import subprocess
import sys
from collections import Counter
from contextlib import closing
from hashlib import sha256
from pathlib import Path
from time import perf_counter
from typing import Any

from PIL import ImageDraw

from docproof.evidence import Box
from docproof.ingestion import ingest
from docproof.math_evaluation import area, duplicates, intersection, iou, match, ratio
from docproof.rendering import pixel_box
from scripts.math_review import sheet

type Record = dict[str, Any]


def contains(outer: Box, inner: Box) -> bool:
    return intersection(outer, inner) >= area(inner) - 1e-6


def measure(items: list[Record], labels: list[Record], level: float) -> Record:
    pred = [c["box"] for c in items]
    refs = [a["box"] for a in labels]
    pairs = match(pred, refs, level)
    dup = duplicates(pred, refs, pairs, level)
    counts: Counter[str] = Counter(
        pages=1,
        pred=len(items),
        refs=len(labels),
        tp=len(pairs),
        fp=len(items) - len(pairs),
        fn=len(labels) - len(pairs),
        duplicates=len(dup),
        free_pages=int(not labels),
        free_fp=len(items) if not labels else 0,
        failed_crops=sum(not p["crop"] for p in items),
    )
    complete = []
    for item in items:
        counts["pred_" + item["kind"]] += 1
    for j, label in enumerate(labels):
        groups = [
            label["kind"],
            label["complexity"],
            label["medium"],
            "supported" if label["medium"] == "text" else "unsupported",
        ]
        counts["critical"] += len(label["critical"])
        for key in groups:
            counts["refs_" + key] += 1
            counts["hits_" + key] += int(j in pairs.values())
    sums = dict(iou=0.0, coverage=0.0, excess=0.0)
    for i, j in pairs.items():
        sums["iou"] += iou(pred[i], refs[j])
        if items[i]["kind"] == labels[j]["kind"]:
            counts["classified"] += 1
            counts["correct_" + items[i]["kind"]] += 1
        counts["critical_matched"] += len(labels[j]["critical"])
        if not items[i]["crop"]:
            continue
        crop = items[i]["crop"]["pdf_box"]
        sums["coverage"] += intersection(crop, refs[j]) / area(refs[j])
        sums["excess"] += 1 - intersection(crop, refs[j]) / area(crop)
        counts["retained"] += sum(contains(crop, b) for b in labels[j]["critical"])
        if contains(crop, refs[j]):
            complete.append(i)
        if labels[j]["equation_number"] and intersection(
            crop, labels[j]["equation_number"]
        ):
            counts["number_overlap"] += 1
    counts["complete"] = len(complete)
    return dict(
        counts=dict(counts),
        sums=sums,
        pairs=pairs,
        duplicates=dup,
        false_positives=[i for i in range(len(items)) if i not in pairs],
        misses=[j for j in range(len(refs)) if j not in pairs.values()],
        incomplete=[i for i in pairs if i not in complete],
    )


def summarize(records: list[Record]) -> Record:
    c: Counter[str] = Counter()
    for row in records:
        c.update(row["counts"])
    t = c["tp"]
    return dict(
        counts=dict(c),
        precision=ratio(t, c["pred"]),
        recall=ratio(t, c["refs"]),
        f1=ratio(2 * t, c["pred"] + c["refs"]),
        type_accuracy=ratio(c["classified"], t),
        fp_per_page=ratio(c["fp"], c["pages"]),
        candidates_per_page=ratio(c["pred"], c["pages"]),
        complete_matched=ratio(c["complete"], t),
        complete_overall=ratio(c["complete"], c["refs"]),
        critical_lost=c["critical"] - c["retained"],
        critical_lost_matched=c["critical_matched"] - c["retained"],
        means={
            k: ratio(sum(r["sums"][k] for r in records), t)
            for k in ("iou", "coverage", "excess")
        },
        group_recall={
            k: ratio(c["hits_" + k], c["refs_" + k])
            for k in (
                "INLINE",
                "DISPLAY",
                "simple",
                "complex",
                "supported",
                "unsupported",
                "text",
                "image",
                "vector",
                "broken",
            )
        },
        typed_precision={
            k: ratio(c["correct_" + k], c["pred_" + k])
            for k in ("INLINE", "DISPLAY", "UNCERTAIN")
        },
    )


def review(
    path: Path, out: Path, items: list[Record], labels: list[Record], row: Record
) -> None:
    with (
        ingest(path) as (doc, _),
        closing(doc[0]) as pg,
        closing(pg.render(2, may_draw_forms=False)) as bm,
        bm.to_pil() as im,
    ):
        draw = ImageDraw.Draw(im)
        mapping = bm.get_posconv(pg)
        colors = {
            "Reference": "#228647",
            "Miss": "#bd192d",
            "Match": "#0055aa",
            "FP": "#9b2592",
            "Duplicate": "#623909",
            "Incomplete": "#ce6100",
        }
        for j, label in enumerate(labels):
            key = "Miss" if j in row["misses"] else "Reference"
            draw.rectangle(
                pixel_box(mapping, label["box"], *im.size), outline=colors[key], width=3
            )
        for i, item in enumerate(items):
            status = "Match"
            if i in row["duplicates"]:
                status = "Duplicate"
            elif i in row["false_positives"]:
                status = "FP"
            elif i in row["incomplete"]:
                status = "Incomplete"
            x, y, r, b = pixel_box(mapping, item["box"], *im.size)
            draw.rectangle(
                (x - 2, y - 2, r + 2, b + 2), outline=colors[status], width=2
            )
            draw.text(
                (x, y - 21),
                item["id"] + " " + item["kind"],
                fill=colors[status],
                font_size=15,
            )
        for k, (key, color) in enumerate(colors.items()):
            draw.text((8 + 130 * k, 6), key, fill=color, font_size=18)
        im.save(out)


def evaluate(root: Path, out: Path, split: str) -> None:
    if split not in ("dev", "held"):
        raise ValueError(split)
    frozen = Path("docs/research/math-split.json").read_bytes()
    if frozen != (root / "manifest.json").read_bytes():
        raise ValueError("Split mismatch")
    out.mkdir(parents=True, exist_ok=False)
    manifest = json.loads(frozen)
    names = tuple(n for n in manifest if manifest[n]["split"] == split)
    results: Record = {}
    modes = ["baseline", "combined"]
    if split == "dev":
        modes += ["symbols", "typography", "spatial"]
    for mode in modes:
        dest = out / mode
        dest.mkdir()
        pages: Record = {}
        for name in names:
            source = root / f"{name}.pdf"
            annotation = (root / f"{name}.json").read_bytes()
            spec = manifest[name]
            if sha256(annotation).hexdigest() != spec["annotations_sha256"]:
                raise ValueError("Label drift")
            labels = json.loads(annotation)["annotations"]
            output = dest / f"{name}.json"
            crops = dest / name
            start = perf_counter()
            subprocess.run(
                [
                    Path(sys.executable).with_name("docproof"),
                    "localize",
                    source,
                    "--page",
                    "1",
                    "--detector",
                    mode,
                    "--output",
                    output,
                    "--overlay",
                    dest / f"{name}-detected.png",
                    "--crops-dir",
                    crops,
                ],
                check=True,
                timeout=35,
            )
            elapsed = round(1000 * (perf_counter() - start), 3)
            report = json.loads(output.read_bytes())
            if (
                not spec["sha256"]
                == report["document"]["sha256"]
                == sha256(source.read_bytes()).hexdigest()
            ):
                raise ValueError("Source drift")
            items = report["pages"][0]["candidates"]
            for item in items:
                if crop := item["crop"]:
                    if (
                        sha256((crops / crop["filename"]).read_bytes()).hexdigest()
                        != crop["sha256"]
                    ):
                        raise ValueError("Crop mismatch")
            pages[name] = {
                "ms": elapsed,
                "50": measure(items, labels, 0.5),
                "75": measure(items, labels, 0.75),
            }
            review(source, dest / f"{name}.png", items, labels, pages[name]["50"])
        sheet(dest, names, dest / "review.png")
        results[mode] = dict(
            pages=pages,
            mean_ms=sum(p["ms"] for p in pages.values()) / len(names),
            metrics={
                k: summarize([p[k] for p in pages.values()]) for k in ("50", "75")
            },
        )
        for k, m in results[mode]["metrics"].items():
            print(
                mode,
                k,
                m["counts"]["tp"],
                m["counts"]["pred"],
                m["counts"]["refs"],
                m["complete_matched"],
                m["critical_lost_matched"],
            )
    (out / "results.json").write_text(
        json.dumps(results, indent=2, sort_keys=True) + "\n"
    )


if __name__ == "__main__":
    evaluate(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3])
