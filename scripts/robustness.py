"""Run the locked factorial comparison only on trusted fixture inputs."""

import json
import resource
import subprocess
import sys
from collections import Counter
from hashlib import sha256
from pathlib import Path
from time import perf_counter
from typing import Any

from docproof.math_evaluation import area, duplicates, intersection, ratio
from scripts.assignment import assign
from scripts.evaluate_math import contains

type Record = dict[str, Any]
MANIFEST = Path("docs/research/math-split-v2.json")


def score(data: Record, ann: Record, threshold: float, supported: bool) -> Record:
    labels = [a for a in ann["labels"] if not supported or a["medium"] == "text"]
    chars = data["source"]["pages"][0]["characters"]
    items = data["pages"][0]["candidates"]
    pred = [c["box"] for c in items]
    refs = [a["box"] for a in labels]
    pairs = assign(pred, refs, threshold)
    dup = duplicates(pred, refs, pairs, threshold)
    misses = [j for j in range(len(labels)) if j not in pairs.values()]
    false = [i for i in range(len(items)) if i not in pairs]
    counts = Counter(
        pages=1,
        pred=len(pred),
        refs=len(refs),
        tp=len(pairs),
        fp=len(false),
        fn=len(misses),
        duplicates=len(dup),
        negative=int(not ann["labels"]),
        negative_fp=0 if ann["labels"] else len(pred),
        failed=sum("pdf_box" not in c["crop"] for c in items),
    )
    for j, a in enumerate(labels):
        for key in [a["kind"], a["medium"], "complex" if a["complex"] else "simple"]:
            counts[key] += 1
            counts["hit_" + key] += int(j not in misses)
        counts["critical"] += len(a["critical"])
    audit = {}
    excess = 0.0
    for i, j in pairs.items():
        c = items[i]
        label = labels[j]
        crop = c["crop"]
        if "pdf_box" not in crop:
            continue
        box = crop["pdf_box"]
        members = set(c["indices"])
        extra = [
            ch["index"]
            for ch in chars
            if ch["index"] not in members
            and ch["box"]
            and ch["char"]
            and not ch["char"].isspace()
            and intersection(ch["box"], box)
        ]
        lost = [k for k, b in label["critical"].items() if not contains(box, b)]
        ready = crop.get("status") == "READY_FOR_RECOGNITION"
        counts["ready"] += int(ready)
        counts["ready_lost"] += len(lost) if ready else 0
        counts["retained"] += len(label["critical"]) - len(lost)
        counts["lost_matched"] += len(lost)
        counts["generated"] += 1
        counts["complete"] += int(contains(box, refs[j]))
        counts["proxy"] += int(bool(extra))
        counts["number"] += int(
            any(a["number"] and intersection(a["number"], box) for a in ann["labels"])
        )
        counts["table"] += int(any(intersection(t, box) for t in ann["table"]))
        counts["other_math"] += int(
            any(a != label and intersection(a["box"], box) for a in ann["labels"])
        )
        excess += 1 - intersection(box, refs[j]) / area(box)
        audit[i] = dict(extra=extra, lost=lost, complete=contains(box, refs[j]))
    counts["lost"] = counts["critical"] - counts["retained"]
    return dict(
        counts=dict(counts),
        pairs=pairs,
        misses=misses,
        false=false,
        dup=dup,
        audit=audit,
        excess_sum=excess,
    )


def aggregate(rows: list[Record]) -> Record:
    c: Counter[str] = Counter()
    for row in rows:
        c.update(row["counts"])
    tp = c["tp"]
    return dict(
        counts=dict(c),
        precision=ratio(tp, c["pred"]),
        recall=ratio(tp, c["refs"]),
        f1=ratio(2 * tp, c["pred"] + c["refs"]),
        fp_per_page=ratio(c["fp"], c["pages"]),
        matched_complete=ratio(c["complete"], tp),
        overall_complete=ratio(c["complete"], c["refs"]),
        retention=ratio(c["retained"], c["critical"]),
        proxy=ratio(c["proxy"], tp),
        excess=ratio(sum(row["excess_sum"] for row in rows), c["generated"]),
        group_recall={
            k: ratio(c["hit_" + k], c[k])
            for k in ("inline", "display", "complex", "text", "image", "vector")
        },
    )


def evaluate(root: Path, out: Path, split: str) -> None:
    if split not in ("dev", "final"):
        raise ValueError(split)
    out.mkdir(parents=True)
    manifest = MANIFEST.read_bytes()
    if (root / "manifest.json").read_bytes() != manifest:
        raise ValueError("Manifest mismatch")
    result: Record = dict(split=split, manifest=sha256(manifest).hexdigest(), runs={})
    for mode in "ABCD":
        folder = out / mode
        folder.mkdir()
        pages: Record = {}
        for name, entry in json.loads(manifest).items():
            if entry["split"] != split:
                continue
            source = root / (name + ".pdf")
            raw = (root / (name + ".json")).read_bytes()
            assert sha256(raw).hexdigest() == entry["annotations_sha256"]
            assert sha256(source.read_bytes()).hexdigest() == entry["sha256"]
            ann = json.loads(raw)
            dest = folder / (name + ".json")
            start = perf_counter()
            subprocess.run(
                [
                    str(Path(sys.executable).with_name("docproof")),
                    "localize",
                    source,
                    "--page",
                    "1",
                    "--output",
                    dest,
                    "--overlay",
                    folder / (name + ".png"),
                    "--crops-dir",
                    folder / name,
                    "--detector",
                    "combined" if mode in "AB" else "combined-v2",
                    *(["--adaptive"] if mode in "BD" else []),
                ],
                check=True,
                timeout=40,
            )
            elapsed = perf_counter() - start
            data = json.loads(dest.read_bytes())
            assert (
                data["document"]["sha256"]
                == sha256(source.read_bytes()).hexdigest()
                == entry["sha256"]
            )
            pages[name] = dict(
                ms=round(elapsed * 1000, 2),
                **{
                    key + str(t): score(data, ann, t / 100, scope)
                    for key, scope in [("all", False), ("text", True)]
                    for t in (50, 75)
                },
            )
        result["runs"][mode] = dict(
            pages=pages,
            ms=sum(p["ms"] for p in pages.values()),
            bytes=sum(p.stat().st_size for p in folder.rglob("*") if p.is_file()),
            metrics={
                k: aggregate([p[k] for p in pages.values()])
                for k in ("all50", "all75", "text50", "text75")
            },
        )
    result["children_maxrss"] = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
    for a, b in ("AB", "CD"):
        for name, p in result["runs"][a]["pages"].items():
            for key in ("all50", "all75", "text50", "text75"):
                assert p[key]["pairs"] == result["runs"][b]["pages"][name][key]["pairs"]
    (out / "results.json").write_text(
        json.dumps(result, sort_keys=True, indent=2) + "\n"
    )


if __name__ == "__main__":
    evaluate(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3])
