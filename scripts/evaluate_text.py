"""Measure synthetic development cases via the installed CLI. No network or OCR."""

import json
import platform
import subprocess
import sys
from collections import Counter
from collections.abc import Sequence
from hashlib import sha256
from importlib.metadata import version
from itertools import combinations
from pathlib import Path
from time import perf_counter

from PIL import Image, ImageDraw

from scripts.fixtures import BOXES
from scripts.text_cases import CASES, MATH, REGIONS, generate


def distance(a: Sequence[str], b: Sequence[str]) -> int:
    row = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        nxt = [i]
        for j, y in enumerate(b, 1):
            nxt.append(min(row[j] + 1, nxt[-1] + 1, row[j - 1] + (x != y)))
        row = nxt
    return row[-1]


def evaluate(folder: Path) -> None:
    source = folder / "sources"
    generate(source)
    totals: Counter[str] = Counter()
    rows = {}
    sheet = Image.new("RGB", (4 * 420, 5 * 356), "#e0e9ee")
    draw = ImageDraw.Draw(sheet)
    for index, (name, ref) in enumerate(CASES.items()):
        path = source / f"{name}.pdf"
        out = folder / f"{name}.json"
        overlay = folder / f"{name}.png"
        before = sha256(path.read_bytes()).hexdigest()
        start = perf_counter()
        subprocess.run(
            [
                Path(sys.executable).with_name("docproof"),
                "extract",
                path,
                "--page",
                "1",
                "--overlay",
                overlay,
                "--output",
                out,
            ],
            check=True,
            timeout=35,
        )
        ms = round(1000 * (perf_counter() - start), 2)
        data = json.loads(out.read_bytes())
        assert (
            before
            == data["document"]["sha256"]
            == sha256(path.read_bytes()).hexdigest()
        )
        p = data["pages"][0]
        chars = p["characters"]
        blocks = p["blocks"]
        raw = p["raw_text"].replace("\r\n", "\n")
        target = "\n".join(ref.blocks)
        expected = target.splitlines()
        lines = [r["text"] for r in p["lines"]]
        predicted = [r["text"] for r in blocks]
        counts = Counter(
            {
                "pages": 1,
                "class_correct": int(p["content"]["classification"] == ref.kind),
                "records": len(chars),
                "mapped": sum(c["text_index"] is not None for c in chars),
                "map_errors": sum(c["map_error"] is True for c in chars),
                "missing_scalar": sum(c["char"] is None for c in chars),
                "no_box": sum(c["box"] is None for c in chars),
                "generated": sum(c["generated"] is True for c in chars),
                "ref_chars": len(target),
                "char_edits": distance(target, raw),
                "ref_words": len(target.split()) if ref.prose else 0,
                "word_edits": distance(target.split(), raw.split()) if ref.prose else 0,
                "ref_lines": len(expected),
                "lines": len(lines),
                "exact_lines": sum((Counter(lines) & Counter(expected)).values()),
                "ref_blocks": len(ref.blocks),
                "blocks": len(blocks),
                "exact_blocks": sum(
                    (Counter(predicted) & Counter(ref.blocks)).values()
                ),
                "json_bytes": out.stat().st_size,
            }
        )
        order = {b["text"]: b["id"] for b in blocks}
        for a, b in combinations(ref.blocks, 2):
            counts["pairs"] += 1
            if a in order and b in order:
                counts["matched_pairs"] += 1
                for key in ("inferred_order", "extraction_order"):
                    counts[key] += int(p[key].index(order[a]) < p[key].index(order[b]))
        regions = (
            REGIONS
            if name == "columns"
            else (((68, 575, 270, 595), *BOXES) if ref.blocks == MATH else ())
        )
        for region, label in zip(regions, ref.blocks, strict=False):
            counts["region_expected"] += sum(not s.isspace() for s in label)
            for block in blocks:
                if block["text"] != label:
                    continue
                for j in block["indices"]:
                    c = chars[j]
                    if c["box"] and c["char"] and not c["char"].isspace():
                        x, y, r, t = c["box"]
                        left, bottom, right, top = region
                        counts["aligned"] += int(
                            left <= x <= r <= right and bottom <= y <= t <= top
                        )
        totals.update(counts)
        rows[name] = dict(
            ms=ms,
            sha256=before,
            counts=dict(counts),
            observed=p["content"]["classification"],
            warnings=p["warnings"],
            raw=raw,
            expected=target,
            inferred=predicted,
        )
        x, y = index % 4 * 420, index // 4 * 356
        draw.text((x + 10, y + 4), name, fill="#15364c", font_size=18)
        with Image.open(overlay) as im:
            im.thumbnail((410, 320))
            sheet.paste(im, (x + 5, y + 30))
    sheet.save(folder / "review.png")
    sheet.close()
    record = dict(
        python=platform.python_version(),
        machine=platform.machine(),
        versions={
            pkg: version(pkg)
            for pkg in ("docproof", "pypdfium2", "pillow", "reportlab")
        },
        totals=dict(totals),
        cases=rows,
    )
    (folder / "results.json").write_text(
        json.dumps(record, indent=2, sort_keys=True) + "\n"
    )
    print(totals)


if __name__ == "__main__":
    evaluate(Path(sys.argv[1]))
