"""Source-only annotations and contact sheets. Run only on synthetic fixtures."""

import json
from contextlib import closing
from pathlib import Path

from PIL import Image, ImageDraw

from docproof.ingestion import ingest
from docproof.rendering import pixel_box
from scripts.math_cases import DEV, HELD


def sheet(root: Path, names: tuple[str, ...], target: Path) -> None:
    with Image.new("RGB", (4 * 355, 500 * ((len(names) + 3) // 4)), "#e0e9ee") as grid:
        for i, name in enumerate(names):
            with Image.open(root / f"{name}.png") as img:
                img.thumbnail((350, 480))
                x, y = i % 4 * 355, i // 4 * 500
                ImageDraw.Draw(grid).text((x + 6, y), name, fill="black", font_size=15)
                grid.paste(img, (x, y + 19))
        with target.open("xb") as out:
            grid.save(out, "PNG")


def ground_truth(root: Path, target: Path, names: tuple[str, ...]) -> None:
    target.mkdir(parents=True, exist_ok=False)
    for name in names:
        refs = json.loads((root / f"{name}.json").read_bytes())["annotations"]
        with (
            ingest(root / f"{name}.pdf") as (doc, _),
            closing(doc[0]) as pg,
            closing(pg.render(2, may_draw_forms=False)) as bm,
            bm.to_pil() as img,
        ):
            draw = ImageDraw.Draw(img)
            for ref in refs:
                rect = pixel_box(bm.get_posconv(pg), ref["box"], *img.size)
                draw.rectangle(rect, outline="#07885a", width=2)
            img.save(target / f"{name}.png")
    sheet(target, names, target / "sheet.png")


if __name__ == "__main__":
    ground_truth(Path("outputs/math-v1"), Path("outputs/reference-v1"), DEV + HELD)
