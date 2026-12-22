"""Join private reference labels only after the blind reports are saved."""

import sys
from collections import Counter
from pathlib import Path
from statistics import median

from docproof.cli import publish
from docproof.math_evaluation import duplicates, intersection
from docproof.math_evidence import encode
from docproof.recognize import SUCCESS
from docproof.review_store import obj, preview
from docproof.source_region import Record, digest, require
from scripts.assignment import assign
from scripts.evaluate_math import contains
from scripts.evaluate_verification import metrics
from scripts.external_eval import ROOT, check, dataset


def references(data: Record, path: Path) -> Record:
    check(path, data["references"])
    refs = obj(path.read_bytes())
    ids = [str(r["id"]) for p in data["pages"] for r in p["regions"]]
    require(
        sorted(ids) == sorted(refs)
        and all(isinstance(v, str) and v for v in refs.values()),
        "Labels",
    )
    return refs


def fscore(tp: int, p: int, n: int) -> Record:
    return dict(
        tp=tp,
        predicted=p,
        references=n,
        precision=tp / p if p else None,
        recall=tp / n if n else None,
        f1=2 * tp / (n + p) if p + n else None,
    )


def aggregate(rows: list[Record]) -> Record:
    ok = [r for r in rows if r["success"]]
    verified = [r for r in ok if "methods" in r]
    subsets = {
        "all": verified,
        "correct": [r for r in verified if r["correct"] is True],
        "wrong": [r for r in verified if r["correct"] is False],
        "uncertain": [r for r in verified if r["correct"] is None],
    }
    for field in ["supported", "incomplete", "unreliable", "complex"]:
        for b in (True, False):
            subsets[field + str(b)] = [r for r in verified if r[field] is b]
    return dict(
        n=len(rows),
        success=len(ok),
        raw=sum(r["exact"] for r in ok),
        normalized=sum(r["normal"] for r in ok),
        parse=Counter(r["parse"] for r in ok),
        unsupported=Counter(r["issue"] for r in ok if r["issue"]).most_common(),
        errors=Counter(r["label"] for r in rows),
        validated=sum(r["valid"] for r in ok),
        median_wall_ms=median(r["wall"] for r in rows) if rows else None,
        peak_bytes=max((r["rss"] for r in rows), default=0),
        verification_ms=median(r["verify_ms"] for r in verified) if verified else None,
        comparisons={
            k: {m: metrics(v, m) for m in "ABCDE"} for k, v in subsets.items()
        },
    )


def score(root: Path, judgments: Record) -> Record:
    data = dataset()
    refs = references(data, ROOT / "refs.json")
    pages = []
    counts: Counter[str] = Counter()
    records: list[Record] = []
    strata: Counter[str] = Counter()
    for page in data["pages"]:
        k = page["id"]
        folder = root / k
        path = folder / "loc.json"
        items = (
            obj(path.read_bytes())["pages"][0]["candidates"] if path.exists() else []
        )
        labels = page["regions"]
        pred = [tuple(i["crop"]["detected_pixels"]) for i in items]
        boxes = [tuple(i["pixels"]) for i in labels]
        pairs = assign(pred, boxes, 0.5)
        tight = assign(pred, boxes, 0.75)
        inverse = {v: j for j, v in pairs.items()}
        headings = (
            (folder / "partial.html").read_text()
            if (folder / "partial.html").exists()
            else ""
        )
        pg = dict(
            id=k,
            family=page["family"],
            loc=path.exists(),
            **fscore(len(pairs), len(items), len(labels)),
            tight=len(tight),
            draft=bool(headings),
            partial="Partial research draft" in headings,
            links=headings.count('href="#ref-'),
            math=headings.count("<math "),
            duplicates=len(duplicates(pred, boxes, pairs, 0.5)),
            mixed=headings.count("Mixed line "),
            heading_roles=headings.count("<h3>"),
            gaps="Unresolved" in headings,
        )
        pages.append(pg)
        counts.update(
            pred=len(items),
            refs=len(labels),
            matches=len(pairs),
            tight=len(tight),
            duplicates=pg["duplicates"],
        )
        for item in items:
            strata["pred_" + item["kind"]] += 1
        for j, r in enumerate(labels):
            ref = refs[str(r["id"])]
            expected = preview(ref, "inline").record()
            supported = bool(expected["validation"] and not r["uncertain"])
            typ = "DISPLAY" if r["display"] else "INLINE"
            for group in (
                typ,
                "complex" if r["complex"] else "simple",
                "supported" if supported else "other",
            ):
                strata[group] += 1
                strata["hit_" + group] += int(j in inverse)
                strata["tight_" + group] += int(j in tight.values())
            for arm in ("A", "B"):
                if arm == "B" and j not in inverse:
                    continue
                candidate = items[inverse[j]] if arm == "B" else None
                tag = arm + str(r["id"])
                job = folder / (arm + candidate["id"] if candidate else tag)
                ocr = obj((job / "ocr.json").read_bytes())
                report = obj((job / "report.json").read_bytes())
                check(job / "crop.png", ocr["input_sha256"])
                complete = True
                if candidate:
                    crop = candidate["crop"]
                    box = tuple(crop["pixels"])
                    complete = contains(box, boxes[j])
                    counts.update(
                        complete=int(complete),
                        interference=int(bool(crop["hit_count"])),
                        neighbor=int(
                            any(
                                intersection(box, b) > 0
                                for h, b in enumerate(boxes)
                                if h != j
                            )
                        ),
                        type_agreement=int(typ == candidate["kind"]),
                    )
                raw = ocr["raw"] or ""
                e = preview(raw, "inline")
                parsed = e.record()
                normal = bool(
                    parsed["normalized"]
                    and parsed["normalized"] == expected["normalized"]
                )
                label = judgments.get(tag, "unknown")
                require(
                    label
                    in {
                        "faithful",
                        "critical",
                        "structural",
                        "incomplete",
                        "unknown",
                        "format",
                        "extra",
                    },
                    "Label",
                )
                correct = (
                    None
                    if label == "unknown" or r["uncertain"]
                    else label in ("faithful", "format")
                )
                checks = {name: v["status"] for name, v in report["checks"].items()}
                records.append(
                    dict(
                        tag=tag,
                        page=k,
                        job=job.name,
                        group=arm,
                        complex=r["complex"],
                        supported=supported,
                        incomplete=not complete if candidate else None,
                        success=ocr["status"] == SUCCESS,
                        status=ocr["status"],
                        exact=ref == raw,
                        normal=normal,
                        parse=e.status,
                        valid=bool(e.validation),
                        issue=e.error.token if e.error else None,
                        wall=ocr["wall_ms"],
                        rss=ocr.get("peak_rss", 0),
                        verify_ms=obj((job / "time.json").read_bytes())["wall"] / 1e6,
                        label=label,
                        correct=correct,
                        critical=label in ("critical", "structural", "incomplete"),
                        methods=report["methods"],
                        checks=checks,
                        unreliable=checks.get("quality") != "SATISFIED",
                        findings=[key for key, v in checks.items() if v == "MISMATCH"],
                        prediction=digest(raw.encode()),
                        report=digest((job / "report.json").read_bytes()),
                    )
                )
    require(set(judgments) <= {r["tag"] for r in records}, "Unknown case")
    return dict(
        pages=pages,
        counts=counts,
        strata=strata,
        localization=[
            fscore(counts[k], counts["pred"], counts["refs"])
            for k in ("matches", "tight")
        ],
        arms={a: aggregate([r for r in records if r["group"] == a]) for a in "AB"},
        rows=records,
    )


if __name__ == "__main__":
    publish(
        Path(sys.argv[3]),
        encode(score(Path(sys.argv[1]), obj(Path(sys.argv[2]).read_bytes()))),
    )
