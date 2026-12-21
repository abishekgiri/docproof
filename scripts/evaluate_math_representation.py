"""Replay the frozen Phase 3 development data. Timings go to stdout only."""

import argparse
import json
import resource
import sys
from collections import Counter
from dataclasses import asdict
from html import escape
from pathlib import Path
from statistics import median
from time import perf_counter_ns
from typing import Any
from xml.etree import ElementTree as ET

from docproof.math_evidence import (
    Evidence,
    compare,
    convert,
    encode,
    parse,
    recognition,
)
from docproof.mathml import NS

DOC = Path("docs/research")


def signature(node: ET.Element) -> str:
    tag = node.tag.removeprefix("{" + NS + "}")
    if len(node):
        return tag + "(" + " ".join(map(signature, node)) + ")"
    return tag + ":" + (node.text or "")


def fixtures(out: Path) -> dict[str, Any]:
    cases = json.loads((DOC / "math-representation-manifest.json").read_bytes())
    result: dict[str, Any] = {}
    for group in ("mutations", "controls", "reject"):
        pairs = {}
        for label, a, b in cases[group]:
            left, right = convert(parse(a)), convert(parse(b))
            report = compare(left, right)
            pairs[label] = report["status"]
            (out / f"{group}-{len(pairs)}.json").write_bytes(
                encode(
                    dict(
                        label=label,
                        left=left.record(),
                        right=right.record(),
                        report=report,
                    )
                )
            )
        result[group] = pairs
    result["unsafe"] = {s: convert(parse(s)).status for s in cases["unsafe"]}
    actual = {}
    for raw, target in cases["expected"].items():
        e = convert(parse(raw))
        observed = signature(ET.fromstring(e.xml)[0]) if e.xml else e.status
        actual[raw] = dict(observed=observed, match=target == observed)
    result["structures"] = actual
    return result


def run(out: Path) -> None:
    out.mkdir(parents=True, exist_ok=False)
    pilot = json.loads((DOC / "phase2b-results.json").read_bytes())
    dataset = json.loads((DOC / "recognition-dataset-manifest.json").read_bytes())
    lookup = {(r["id"], r["condition"]): r for r in pilot["rows"]}
    records: dict[str, Any] = {}
    counts = {k: Counter[str]() for k in ("reference", "A", "B")}
    page = [
        '<!doctype html><html lang="en"><meta charset="utf-8">',
        '<meta http-equiv="Content-Security-Policy" content="default-src \'none\'">',
        "<title>DocProof notation review</title><h1>Unverified notation</h1>",
    ]
    timings: dict[str, list[int]] = {
        "parse_ns": [],
        "generate_validate_ns": [],
        "bytes": [],
    }
    for entry in dataset:
        key = entry["id"]
        provenance = dict(
            id=key,
            page=entry["page"],
            page_index=entry["page_index"],
            source_sha256=entry["sha256"],
            annotation_box=entry["label"]["box"],
        )
        block = entry["label"]["kind"] == "display"
        ref: Evidence | None = None
        for condition, counter in counts.items():
            name = f"{key}-{condition}"
            page.append(f"<h2>{escape(name)}</h2>")
            if condition == "reference":
                start = perf_counter_ns()
                e = parse(entry["latex"], provenance, block)
            else:
                row = lookup[key, condition]
                if "raw" not in row:
                    records[name] = dict(status=row["status"])
                    counter["missing"] += 1
                    page.append("<p>Missing crop</p>")
                    continue
                assert row["source_sha256"] == entry["sha256"]
                source = row["source"]
                assert row["input_sha256"] == source.get("crop", source)["sha256"]
                evidence = {**row, **provenance, "model": pilot["model"]}
                start = perf_counter_ns()
                e = recognition(evidence, block)
            mid = perf_counter_ns()
            e = convert(e)
            end = perf_counter_ns()
            timings["parse_ns"].append(mid - start)
            counter["submitted"] += 1
            if e.tree:
                counter["parsed"] += 1
                timings["generate_validate_ns"].append(end - mid)
            if e.validation and e.xml:
                counter["validated"] += 1
                timings["bytes"].append(e.validation.size)
                (out / f"{name}.mml").write_bytes(e.xml.encode())
            if e.xml or e.status == "OUTPUT_VALIDATION_FAILED":
                counter["generated"] += 1
            info: dict[str, Any] = dict(
                status=e.status,
                raw=e.raw,
                warnings=e.uncertainty(),
                error=asdict(e.error) if e.error else None,
                bytes=e.validation.size if e.validation else None,
            )
            if ref is None:
                ref = e
            else:
                delta = compare(ref, e)
                info["comparison"] = delta
                counter[str(delta["status"])] += 1
            records[name] = info
            (out / f"{name}.json").write_bytes(encode(e.record()))
            page.extend(
                [
                    f"<pre>{escape(e.raw)}</pre>",
                    e.xml or escape(e.status),
                    f"<p>{escape(', '.join(e.uncertainty()))}</p>",
                ]
            )
    results = dict(
        schema="phase3-1", counts=counts, records=records, fixtures=fixtures(out)
    )
    (out / "results.json").write_bytes(encode(results))
    (out / "review.html").write_text("\n".join(page + ["</html>"]), encoding="utf8")
    print(counts)
    print(
        {
            k: (len(v), min(v), median(v), max(v), sum(v))
            for k, v in timings.items()
            if v
        }
    )
    print(sys.platform, "ru_maxrss", resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    run(parser.parse_args().out)
