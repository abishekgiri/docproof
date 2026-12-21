"""Frozen, paired pilot. Model input consists only of PNGs."""

import argparse
import json
import re
from contextlib import closing
from hashlib import sha256
from pathlib import Path
from statistics import median

from docproof.recognize import ROOT, SUCCESS, Local, Record, serialize
from scripts.evaluate_text import distance

DATASET = Path("docs/research/recognition-dataset-manifest.json")


def normalize(s: str) -> str:
    """Ignore math spaces while retaining control-word boundaries."""
    if re.search(r"\\(?:text|mbox|operatorname|verb)|%|\\\s", s):
        return s
    tokens = re.findall(r"\\[A-Za-z]+|\\.|[^\s]", s)
    output = []
    for i, token in enumerate(tokens):
        if (
            i
            and tokens[i - 1].startswith("\\")
            and tokens[i - 1][-1].isalpha()
            and token[0].isalpha()
        ):
            output.append(" ")
        output.append(token)
    return "".join(output)


def measure(ref: str, record: Record) -> Record:
    raw = record.get("raw") or ""
    a, b = normalize(ref), normalize(raw)
    ok = record["status"] == SUCCESS
    edits = distance(a, b)
    return dict(
        raw_exact=ok and raw == ref,
        normalized_exact=ok and a == b,
        normalized_output=b,
        normalized_reference=a,
        normalized_edit=edits / max(len(a), len(b), 1),
    )


def summarize(rows: list[Record]) -> Record:
    available = [r for r in rows if r["status"] != "MISSING_CROP"]
    times = [r["wall_ms"] for r in available if r["status"] == SUCCESS]
    warm = [r["wall_ms"] for r in available if r["status"] == SUCCESS and not r["cold"]]
    return dict(
        total=len(rows),
        available=len(available),
        successful=len(times),
        failed=len(available) - len(times),
        missing=len(rows) - len(available),
        raw_exact=sum(r["metrics"]["raw_exact"] for r in rows),
        normalized_exact=sum(r["metrics"]["normalized_exact"] for r in rows),
        mean_edit=sum(r["metrics"]["normalized_edit"] for r in available)
        / len(available)
        if available
        else None,
        median_warm_ms=median(warm) if warm else None,
        slowest_ms=max(times, default=None),
    )


def evaluate(folder: Path, dest: Path, python: Path) -> None:
    dest.mkdir(parents=True)
    manifest = DATASET.read_bytes()
    if (folder / "manifest.json").read_bytes() != manifest:
        raise ValueError("Dataset manifest mismatch")
    results: list[Record] = []
    with closing(Local(python)) as client:
        for item in json.loads(manifest):
            for condition, key in (("A", "reference"), ("B", "automatic")):
                source = item[key]
                if source is None:
                    result: Record = dict(
                        status="MISSING_CROP", schema_version="recognition-1.0"
                    )
                else:
                    path = folder / source["path"]
                    expected = source.get("crop", source)["sha256"]
                    if sha256(path.read_bytes()).hexdigest() != expected:
                        raise ValueError("Crop mismatch")
                    result = client.run(path)
                    if result.get("input_sha256", expected) != expected:
                        raise ValueError("Worker input changed")
                result.update(
                    id=item["id"],
                    condition=condition,
                    source_sha256=item["sha256"],
                    source=source,
                    reference=item["latex"],
                    metrics=measure(item["latex"], result),
                )
                results.append(result)
                with (dest / (item["id"] + "-" + condition + ".json")).open("xb") as f:
                    f.write(serialize(result))
    summary = {k: summarize([r for r in results if r["condition"] == k]) for k in "AB"}
    report = dict(
        dataset_sha256=sha256(manifest).hexdigest(), summary=summary, rows=results
    )
    with (dest / "results.json").open("x") as f:
        json.dump(report, f, sort_keys=True, indent=2, allow_nan=False)
    print(summary)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--python", type=Path, default=ROOT / "env/bin/python")
    args = parser.parse_args()
    evaluate(args.folder, args.output, args.python)
