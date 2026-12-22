"""Secondary diagnostics. Keep private transcripts out of public results."""

import re
import subprocess
import sys
from collections import Counter
from html import unescape
from pathlib import Path

from docproof.cli import publish
from docproof.math_evidence import encode
from docproof.review_store import obj
from docproof.source_region import Record
from scripts.external_eval import ROOT, dataset
from scripts.external_score import references


def words(s: str) -> list[str]:
    return re.findall(r"[a-z]{4,}", s.lower())


def audit(root: Path, score: Record, out: Path) -> None:
    data = dataset()
    refs = references(data, ROOT / "refs.json")
    out.mkdir()
    rows: Record = {}
    for a in data["pages"]:
        k = a["id"]
        draft = root / k / "partial.html"
        if not draft.exists():
            continue
        body = draft.read_text().split("<article>")[1].split("Candidate appendix")[0]
        body = re.sub(r"<details>.*?</details>", "", body, flags=re.S)
        source = subprocess.check_output(
            ["pdftotext", "-layout", str(ROOT / "pages" / (k + ".pdf")), "-"],
            timeout=20,
        ).decode()
        expected = words(source)
        actual = words(unescape(re.sub("<[^>]+>", " ", body)))
        common = Counter(expected) & Counter(actual)
        anchors = [
            w for w in expected if expected.count(w) == 1 and actual.count(w) == 1
        ]
        swaps = sum(
            actual.index(a) > actual.index(b)
            for a, b in zip(anchors, anchors[1:], strict=False)
        )
        rows[k] = dict(
            words=len(expected),
            absent=len(expected) - common.total(),
            anchors=len(anchors),
            inversions=swaps,
        )
    comparisons: Record = {}
    for arm in "AB":
        counts: Counter[str] = Counter()
        for r in score["rows"]:
            if r["group"] != arm:
                continue
            folder = root / r["page"] / r["job"]
            text = (
                subprocess.run(
                    [
                        "tesseract",
                        folder / "crop.png",
                        "stdout",
                        "--psm",
                        "7",
                        "-l",
                        "eng",
                    ],
                    capture_output=True,
                    timeout=20,
                    check=True,
                )
                .stdout.decode()
                .strip()
            )
            publish(out / (r["tag"] + ".txt"), text.encode())
            raw = obj((folder / "ocr.json").read_bytes())["raw"] or ""
            target = refs[r["tag"][1:]]
            counts.update(
                n=1,
                nonempty=int(bool(text)),
                literal=int(text == target),
                simple=int(target.isalnum()),
                simple_exact=int(target.isalnum() and text == target),
                pix_simple=int(target.isalnum() and raw == target),
            )
        comparisons[arm] = counts
    publish(out / "summary.json", encode(dict(pages=rows, tesseract=comparisons)))


if __name__ == "__main__":
    audit(Path(sys.argv[1]), obj(Path(sys.argv[2]).read_bytes()), Path(sys.argv[3]))
