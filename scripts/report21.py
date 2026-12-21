"""Post-run audit. Do not feed visual findings back to the frozen detector."""

import json
import sys
from collections import Counter
from contextlib import closing
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw

from docproof.ingestion import ingest
from docproof.rendering import pixel_box

type Record = dict[str, Any]


def audit(root: Path, run: Path) -> Record:
    data = json.loads((run / "results.json").read_bytes())
    summary: Record = {}
    layout = Image.new("RGB", (1110, 840), "#eff3f6")
    draw = ImageDraw.Draw(layout)
    examples = [
        ("energy", 3),
        ("quadrature", 4),
        ("lab", 1),
        ("lab", 4),
        ("chains", 7),
        ("switching", 3),
    ]
    for col, title in enumerate(
        ["Reference", "A   fixed", "C   fixed", "D   adaptive"]
    ):
        draw.text((col * 275 + 12, 8), title, fill="black", font_size=18)
    for m, record in data["runs"].items():
        counts: Counter[str] = Counter()
        for n, p in record["pages"].items():
            ann = json.loads((root / (n + ".json")).read_bytes())["labels"]
            candidates = json.loads((run / m / (n + ".json")).read_bytes())["pages"][0][
                "candidates"
            ]
            with (
                ingest(root / (n + ".pdf")) as (doc, _),
                closing(doc[0]) as pg,
                closing(pg.render(scale=2, may_draw_forms=False)) as bm,
            ):
                mapping = bm.get_posconv(pg)
                base = bm.to_pil().convert("RGB")
                matched = p["all50"]
                for i, j in matched["pairs"].items():
                    crop = candidates[int(i)]["crop"]
                    if "pixels" not in crop:
                        continue
                    item = ann[j]
                    box = pixel_box(mapping, item["box"], *base.size)
                    part = base.crop(crop["pixels"])
                    with Image.open(run / m / n / crop["filename"]) as saved:
                        assert (
                            part.convert("RGB").tobytes()
                            == saved.convert("RGB").tobytes()
                        )
                    if crop.get("status") == "READY_FOR_RECOGNITION":
                        counts["ready_parts"] += len(item["critical"])
                    # Half-open coordinates. Mask the intersection in place.
                    x, y, r, b = crop["pixels"]
                    left, top, right, bottom = box
                    overlap = (
                        max(x, left) - x,
                        max(y, top) - y,
                        min(r, right) - x,
                        min(b, bottom) - y,
                    )
                    if overlap[2] > overlap[0] and overlap[3] > overlap[1]:
                        part.paste("white", overlap)
                        counts["outside"] -= (overlap[2] - overlap[0]) * (
                            overlap[3] - overlap[1]
                        )
                    counts["outside"] += part.width * part.height
                    ink = sum(part.convert("L").histogram()[:255])
                    counts["ink"] += ink
                    counts["with_exterior_ink"] += int(ink > 0)
                if data["split"] == "final" and m in "ACD":
                    for row, (name, num) in enumerate(examples):
                        if name != n:
                            continue
                        y = 44 + 130 * row
                        if m == "A":
                            draw.text(
                                (12, y), n + " " + str(num), fill="black", font_size=15
                            )
                            source = base.crop(
                                pixel_box(mapping, ann[num - 1]["box"], *base.size)
                            )
                            layout.paste(source, (12, y + 28))
                        col = "ACD".index(m) + 1
                        pred = next(
                            (
                                int(i)
                                for i, j in matched["pairs"].items()
                                if j == num - 1
                            ),
                            None,
                        )
                        if pred is None:
                            draw.text(
                                (col * 275 + 12, y + 28),
                                "Miss",
                                fill="#a30024",
                                font_size=18,
                            )
                        else:
                            item = candidates[pred]
                            draw.text(
                                (col * 275 + 12, y),
                                item["id"],
                                fill="black",
                                font_size=15,
                            )
                            layout.paste(
                                base.crop(item["crop"]["pixels"]),
                                (col * 275 + 12, y + 28),
                            )
        summary[m] = dict(
            metrics=record["metrics"],
            ms=round(record["ms"], 2),
            output_bytes=record["bytes"],
            pixel_audit=dict(counts),
            pages={
                n: dict(
                    ms=p["ms"],
                    matches=p["all50"]["pairs"],
                    false=p["all50"]["false"],
                    misses=p["all50"]["misses"],
                    strict=p["all75"]["pairs"],
                    warnings={
                        i: a
                        for i, a in p["all50"]["audit"].items()
                        if a["extra"] or not a["complete"]
                    },
                )
                for n, p in record["pages"].items()
            },
        )
    if data["split"] == "final":
        with (run / "review" / "paired.png").open("xb") as f:
            layout.save(f, "PNG")
    return dict(
        manifest=data["manifest"], runs=summary, children_maxrss=data["children_maxrss"]
    )


if __name__ == "__main__":
    result = {
        k: audit(Path(sys.argv[1]), Path(d))
        for k, d in zip(["dev", "final"], sys.argv[2:4], strict=True)
    }
    with Path(sys.argv[4]).open("x") as f:
        json.dump(result, f, indent=2, sort_keys=True)
        f.write("\n")
