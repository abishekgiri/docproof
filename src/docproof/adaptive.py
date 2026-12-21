"""Per-side crop planning in device space with linked interference evidence."""

import json
from contextlib import closing
from dataclasses import asdict
from functools import partial
from hashlib import sha256
from io import BytesIO
from math import ceil
from statistics import median

import pypdfium2 as pdf
from PIL import ImageDraw
from PIL.Image import Image

from .evidence import Document, ProcessingError, RenderConfig
from .extraction import encode, extract
from .math_crops import Options, add_image, padded, source_box
from .math_evaluation import intersection
from .math_localization import Candidate, Shape, detect, shapes
from .refine import refine
from .rendering import pixel_box, render
from .text_models import PageText

type Rect = tuple[int, int, int, int]


def request(rect: Rect, em: float, multiline: bool) -> Rect:
    w, h = rect[2] - rect[0], rect[3] - rect[1]
    x = min(128, ceil(min(0.36 * em, 0.09 * w + 0.1 * em)))
    y = min(128, ceil(min(0.45 * em, 0.16 * h + (0.2 if multiline else 0.1) * em)))
    return x, y, x, y


def constrain(rect: Rect, margin: list[int], neighbor: Rect) -> None:
    # Keep at least one guard pixel even in a collision.
    x, y, r, b = rect
    left, t, u, v = neighbor
    for side, gap in enumerate((x - u, y - v, left - r, t - b)):
        if gap >= -1:
            margin[side] = min(margin[side], max(1, gap - 1))


def paint(
    page: PageText,
    marks: list[Shape],
    items: list[Candidate],
    opts: Options,
    adaptive: bool,
    images: dict[str, str],
    image: Image,
    mapping: pdf.PdfPosConv,
) -> None:
    obstacles = [
        ("char", c.index, c.box)
        for c in page.characters
        if c.box and not (c.char or "?").isspace()
    ]
    obstacles.extend((o.kind, o.index, o.box) for o in marks if o.box)
    outlines = []
    for c in items:
        try:
            rect = pixel_box(mapping, c.box, *image.size)
        except ProcessingError:
            c.crop.update(status="CROP_FAILED", reasons=["no visible area"])
            continue
        members = set(c.indices)
        paths = set(c.objects)
        em = median(
            [s for i in members if (s := page.characters[i].size) and s > 0] or [10.0]
        )
        target = (
            request(rect, em * opts.dpi / 72, len(c.lines) > 1)
            if adaptive
            else (opts.padding,) * 4
        )
        margin = list(target)
        x, y, r, b = rect
        region = source_box(
            mapping,
            padded(rect, image.size, max(target) + 1 if max(target) < 128 else 128),
        )
        nearby = []
        uncertain = []
        for kind, index, box in obstacles:
            if index in (members if kind == "char" else paths) or not intersection(
                region, box
            ):
                continue
            nearby.append((kind, index, box))
            if kind != "char":
                uncertain.append((kind, index))
                continue
            char = page.characters[index]
            if (char.size or em) < 0.86 * em and (char.char or "?").isalnum():
                uncertain.append((kind, index))
                continue
            if adaptive:
                try:
                    constrain(rect, margin, pixel_box(mapping, box, *image.size))
                except ProcessingError:
                    continue
        left, t, u, v = margin
        crop = (
            max(0, x - left),
            max(0, y - t),
            min(image.width, r + u),
            min(image.height, b + v),
        )
        actual = (x - crop[0], y - crop[1], crop[2] - r, crop[3] - b)
        pdf_box = source_box(mapping, crop)
        hits = [(k, i) for k, i, a in nearby if intersection(a, pdf_box)]
        clipped = any(a < z for a, z in zip(actual, margin, strict=True))
        reasons = []
        if hits:
            reasons.append("nonmember bounds intersect crop")
        if clipped or 0 in actual:
            reasons.append("edge or absent guard")
        if uncertain or c.warnings or len(c.lines) > 1 or c.objects or page.warnings:
            reasons.append("uncertain mapping, grouping or component extent")
        status = (
            "POSSIBLE_TRUNCATION"
            if clipped or 0 in actual
            else "POSSIBLE_CONTAMINATION"
            if hits
            else "AMBIGUOUS_BOUNDARY"
            if reasons
            else "READY_FOR_RECOGNITION"
        )
        c.crop.update(
            status=status,
            reasons=reasons,
            pixels=crop,
            pdf_box=pdf_box,
            dpi=opts.dpi,
            detected_pixels=rect,
            requested=target,
            actual=actual,
            em=em,
            interference=hits[:64],
            uncertain_elements=uncertain[:64],
            hit_count=len(hits),
            nearby_count=len(nearby),
            nearby=[(k, i) for k, i, a in nearby[:64]],
            policy="size and font scaled with line allowance" if adaptive else "fixed",
            reduced_for_neighbors=margin != list(target),
            page_clamped=clipped,
        )
        if opts.crops:
            with image.crop(crop) as part, BytesIO() as buf:
                part.save(buf, "PNG", dpi=(opts.dpi, opts.dpi))
                data = buf.getvalue()
            add_image(images, c.id, data)
            c.crop.update(filename=c.id + ".png", sha256=sha256(data).hexdigest())
        outlines.append((rect, crop, status))
    if opts.overlay:
        draw = ImageDraw.Draw(image)
        for rect, crop, status in outlines:
            draw.rectangle(
                crop, outline="orange" if status != "READY_FOR_RECOGNITION" else "green"
            )
            draw.rectangle(rect, outline="blue")


def experiment(
    doc: pdf.PdfDocument,
    info: Document,
    number: int | None,
    opts: Options,
    full: bool,
    adaptive: bool,
) -> bytes:
    if opts.overlay and number is None:
        raise ProcessingError("overlay", "Choose one page.")
    if (
        opts.detector not in ("combined", "combined-v2")
        or not 1 <= opts.max_candidates <= 100
        or not 0 <= opts.padding <= 128
    ):
        raise ProcessingError("limits", "Invalid experimental configuration.")
    source, _ = extract(doc, info, number, max_chars=opts.max_chars)
    encode(source)
    total = 0
    images: dict[str, str] = {}
    pages = []
    for p in source.pages:
        with closing(doc[p.page.index]) as pg:
            objects = shapes(pg)
        if opts.detector == "combined-v2":
            items, original = refine(p, info.sha256, objects)
        else:
            items = detect(p, info.sha256, objects, "combined")
            original = items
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
                annotate=partial(paint, p, objects, items, opts, adaptive, images),
            )
            if opts.overlay:
                add_image(images, "overlay", png)
        by_index: dict[int, set[str]] = {}
        for a in items:
            for index in a.indices:
                by_index.setdefault(index, set()).add(a.id)
        pages.append(
            dict(
                page=asdict(p.page),
                objects=[asdict(o) for o in objects],
                status="UNSUPPORTED_SOURCE"
                if not p.content.usable_nonspace
                else "PARTIALLY_SUPPORTED"
                if objects or p.warnings
                else "TEXT_EVIDENCE",
                warnings=[
                    *p.warnings,
                    "No coverage guarantee. Images and paths unread.",
                ],
                original=[
                    dict(
                        id=c.id,
                        box=c.box,
                        indices=c.indices,
                        revised=sorted(
                            {key for i in c.indices for key in by_index.get(i, set())}
                        ),
                        context=c.context,
                        decision="retained or regrouped"
                        if any(i in by_index for i in c.indices)
                        else "named upright identifier range",
                    )
                    for c in original
                ],
                candidates=[asdict(c) for c in items],
                rendering=asdict(frame) if frame else None,
            )
        )
    report: dict[str, object] = dict(
        schema_version="2.1",
        document=asdict(info),
        configuration=dict(
            **asdict(opts), policy="adaptive-v1" if adaptive else "fixed-v1"
        ),
        pages=pages,
        source=asdict(source),
    )
    if not full:
        report = dict(
            sha256=info.sha256,
            pages=len(pages),
            candidates=total,
            detail="Zero candidates does not prove absence. Use --output.",
        )
    header = json.dumps(
        report, sort_keys=True, allow_nan=False, separators=(",", ":")
    ).encode()
    if len(header) > 16_000_000:
        raise ProcessingError("output", "JSON budget exceeded.")
    return header + b"\n\0" + json.dumps(images, separators=(",", ":")).encode()
