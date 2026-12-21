"""Reconstruct review panels from saved evidence without rerunning inference."""

import json
import sys
from contextlib import closing
from pathlib import Path

from PIL import Image, ImageDraw

from docproof.ingestion import ingest
from docproof.rendering import pixel_box


def review(root: Path, run: Path) -> None:
    folder = run / "review"
    folder.mkdir()
    results = json.loads((run / "results.json").read_bytes())["runs"]
    samples: dict[str, list[tuple[str, Path]]] = {m: [] for m in "AD"}
    for name in results["A"]["pages"]:
        ann = json.loads((root / (name + ".json")).read_bytes())["labels"]
        with (
            ingest(root / (name + ".pdf")) as (doc, info),
            closing(doc[0]) as pg,
            closing(pg.render(scale=2, may_draw_forms=False)) as bm,
        ):
            mapping = bm.get_posconv(pg)
            base = bm.to_pil().convert("RGB")
            canvas = Image.new("RGB", (base.width * 2, base.height + 36), "white")
            for k, m in enumerate("AD"):
                panel = base.copy()
                draw = ImageDraw.Draw(panel)
                p = results[m]["pages"][name]["all50"]
                d = json.loads((run / m / (name + ".json")).read_bytes())
                items = d["pages"][0]["candidates"]
                chars = d["source"]["pages"][0]["characters"]
                for j, a in enumerate(ann):
                    draw.rectangle(
                        pixel_box(mapping, a["box"], *base.size),
                        outline="#c10033" if j in p["misses"] else "#12844e",
                        width=3,
                    )
                    for part in a["critical"].values():
                        draw.rectangle(
                            pixel_box(mapping, part, *base.size),
                            outline="#9125c4",
                            width=2,
                        )
                for i, c in enumerate(items):
                    audit = p["audit"].get(str(i), {})
                    for index in audit.get("extra", []):
                        draw.rectangle(
                            pixel_box(mapping, chars[index]["box"], *base.size),
                            outline="#df7410",
                            width=2,
                        )
                    if "pixels" not in c["crop"]:
                        continue
                    box = c["crop"]["pixels"]
                    draw.rectangle(
                        box,
                        outline="#df7410" if audit.get("extra") else "#343439",
                        width=1,
                    )
                    draw.rectangle(
                        pixel_box(mapping, c["box"], *base.size),
                        outline="red" if i in p["false"] else "#0074d9",
                    )
                    draw.text(
                        (box[0], box[1] - 14), str(i + 1), fill="#343439", font_size=12
                    )
                canvas.paste(panel, (k * base.width, 36))
                ImageDraw.Draw(canvas).text(
                    (k * base.width + 8, 4),
                    ("A   v1 fixed" if k == 0 else "D   v2 adaptive")
                    + "    Blue proposal   Green reference   Purple part"
                    "   Orange neighbor   Red FP or miss",
                    fill="black",
                    font_size=22,
                )
                ids = sorted(map(int, p["audit"]))
                take = set(ids[:2])
                for subset in (
                    [i for i in ids if ann[p["pairs"][str(i)]]["complex"]],
                    [i for i in ids if p["audit"][str(i)]["extra"]],
                ):
                    take.update(subset[:1])
                for i in sorted(take):
                    tag = name + " " + items[i]["id"]
                    samples[m].append(
                        (tag, run / m / name / items[i]["crop"]["filename"])
                    )
            canvas.save(folder / (name + ".png"))
    height = max(map(len, samples.values()))
    sheet = Image.new("RGB", (1160, 36 + height * 92), "#f2f4f6")
    draw = ImageDraw.Draw(sheet)
    for k, (m, rows) in enumerate(samples.items()):
        x = k * 580
        draw.text(
            (x + 12, 5),
            m + "   " + str(len(rows)) + " sampled crops",
            fill="black",
            font_size=19,
        )
        for j, (tag, path) in enumerate(rows):
            with Image.open(path) as part:
                part.thumbnail((370, 88))
                y = 36 + j * 92
                draw.text((x + 8, y + 24), tag, fill="black", font_size=17)
                sheet.paste(part, (x + 196, y))
    sheet.save(folder / "sample.png")


if __name__ == "__main__":
    review(Path(sys.argv[1]), Path(sys.argv[2]))
