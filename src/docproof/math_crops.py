"""Bounded workers return encoded PNGs, never filenames for arbitrary writes."""

import base64
import json
from contextlib import closing
from dataclasses import asdict, dataclass
from functools import partial
from hashlib import sha256
from io import BytesIO
from math import isfinite

import pypdfium2 as pdf
from PIL import ImageDraw
from PIL.Image import Image

from .evidence import Box, Document, ProcessingError, RenderConfig
from .extraction import encode, extract
from .math_localization import Candidate, detect, shapes
from .rendering import pixel_box, render

COLORS = {"DISPLAY": "#00649b", "INLINE": "#087341", "UNCERTAIN": "#a24b00"}


@dataclass(frozen=True)
class Options:
    detector: str = "combined"
    padding: int = 10
    overlay: bool = False
    crops: bool = False
    max_candidates: int = 100
    max_chars: int = 20000
    dpi: int = 144
    max_pixels: int = 16_000_000


def padded(
    rect: tuple[int, int, int, int], size: tuple[int, int], pad: int
) -> tuple[int, int, int, int]:
    x, y, r, b = rect
    result = (
        max(0, x - pad),
        max(0, y - pad),
        min(size[0], r + pad),
        min(size[1], b + pad),
    )
    if (
        not 0 <= pad <= 128
        or x >= r
        or y >= b
        or result[0] >= result[2]
        or result[1] >= result[3]
    ):
        raise ProcessingError("crop", "Invalid or empty crop.")
    return result


def source_box(mapping: pdf.PdfPosConv, rect: tuple[int, int, int, int]) -> Box:
    x, y, r, b = rect
    a, c = mapping.to_page(x, y)
    d, e = mapping.to_page(r, b)
    return min(a, d), min(c, e), max(a, d), max(c, e)


def draw_page(
    items: list[Candidate],
    opts: Options,
    images: dict[str, str],
    image: Image,
    mapping: pdf.PdfPosConv,
) -> None:
    visible = []
    for item in items:
        try:
            if not all(map(isfinite, item.box)):
                raise ProcessingError("crop", "Invalid coordinates.")
            rect = pixel_box(mapping, item.box, *image.size)
            crop = padded(rect, image.size, opts.padding)
        except ProcessingError:
            item.warnings.append("crop unavailable")
            continue
        visible.append((item, rect))
        if min(crop[:2]) == 0 or crop[2] == image.width or crop[3] == image.height:
            item.warnings.append("page edge")
        item.crop.update(
            pixels=crop,
            pdf_box=source_box(mapping, crop),
            dpi=opts.dpi,
            padding=opts.padding,
        )
        if opts.crops:
            with image.crop(crop) as part, BytesIO() as buf:
                part.save(buf, "PNG", dpi=(opts.dpi, opts.dpi))
                data = buf.getvalue()
            item.crop.update(filename=item.id + ".png", sha256=sha256(data).hexdigest())
            add_image(images, item.id, data)
    if opts.overlay:
        draw = ImageDraw.Draw(image)
        for candidate, (x, y, r, b) in visible:
            color = COLORS[candidate.kind]
            draw.rectangle((x - 2, y - 2, r + 2, b + 2), outline=color, width=2)
            draw.text(
                (max(0, x - 2), max(0, y - 18)), candidate.id, fill=color, font_size=14
            )
        draw.rectangle((0, 0, 335, 18), fill="white")
        for j, (label, color) in enumerate(COLORS.items()):
            draw.text((4 + 103 * j, 1), label, fill=color, font_size=13)


def add_image(images: dict[str, str], key: str, data: bytes) -> None:
    if sum(map(len, images.values())) + 4 * ((len(data) + 2) // 3) > 48_000_000:
        raise ProcessingError("output", "PNG bundle budget exceeded.")
    images[key] = base64.b64encode(data).decode("ascii")


def localize(
    doc: pdf.PdfDocument,
    info: Document,
    number: int | None,
    opts: Options,
    full: bool = True,
) -> bytes:
    if opts.overlay and number is None:
        raise ProcessingError("overlay", "Choose a page for the overlay.")
    if not 0 <= opts.padding <= 128 or not 1 <= opts.max_candidates <= 100:
        raise ProcessingError(
            "limits", "Use 0–128 padding and 1–100 candidates per page."
        )
    evidence, _ = extract(doc, info, number, max_chars=opts.max_chars)
    encode(evidence)
    images: dict[str, str] = {}
    pages = []
    total = 0
    for p in evidence.pages:
        with closing(doc[p.page.index]) as pg:
            objects = shapes(pg)
        items = detect(p, info.sha256, objects, opts.detector)
        total += len(items)
        if (
            len(items) > opts.max_candidates
            or total > 250
            or (opts.crops and total > 150)
        ):
            raise ProcessingError("candidates", "Candidate or crop budget exceeded.")
        frame = None
        if opts.overlay or (opts.crops and items):
            frame, png = render(
                doc,
                info,
                p.page.number,
                RenderConfig(opts.dpi, opts.max_pixels),
                annotate=partial(draw_page, items, opts, images),
            )
            if opts.overlay:
                add_image(images, "overlay", png)
        status = "ANALYZED_WITH_TEXT_EVIDENCE"
        if p.content.images:
            status = "IMAGE_BASED_CONTENT_PRESENT"
        elif not p.content.usable_nonspace:
            status = "NO_USABLE_TEXT_EVIDENCE"
        elif objects or p.warnings or p.content.other_objects:
            status = "PARTIALLY_SUPPORTED"
        pages.append(
            dict(
                page=asdict(p.page),
                status=status,
                warnings=[
                    *p.warnings,
                    "No coverage guarantee. Images and paths are not read.",
                ],
                objects=[asdict(o) for o in objects],
                candidates=[asdict(i) for i in items],
                rendering=asdict(frame) if frame else None,
            )
        )
    report: dict[str, object] = dict(
        schema_version="2.0",
        document=asdict(info),
        configuration=asdict(opts),
        pages=pages,
        source=asdict(evidence),
    )
    if not full:
        report = dict(
            sha256=info.sha256,
            pages=len(pages),
            candidates=total,
            detail="Use --output for evidence. Zero candidates does not prove absence.",
        )
    header = json.dumps(
        report, sort_keys=True, allow_nan=False, separators=(",", ":")
    ).encode()
    if len(header) > 16_000_000:
        raise ProcessingError("output", "JSON budget exceeded. Select one page.")
    return header + b"\n\0" + json.dumps(images, separators=(",", ":")).encode()
