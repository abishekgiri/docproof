"""Combine text, inferred layout and optional visual evidence in the worker."""

import json
from contextlib import closing
from dataclasses import asdict
from functools import partial
from importlib.metadata import version

import pypdfium2 as pdf
from PIL import ImageDraw
from PIL.Image import Image

from .evidence import Box, Document, ProcessingError, RenderConfig
from .layout import blocks_for, lines_for
from .rendering import pixel_box, render
from .text_adapter import characterize, read_text
from .text_models import Extraction, PageText


def annotate(page: PageText, image: Image, mapping: pdf.PdfPosConv) -> None:
    draw = ImageDraw.Draw(image)

    def outline(box: Box, color: str, pad: int, width: int, label: str = "") -> None:
        try:
            x, y, r, b = pixel_box(mapping, box, *image.size)
        except ProcessingError:
            return
        draw.rectangle((x - pad, y - pad, r + pad, b + pad), outline=color, width=width)
        if label:
            x = max(0, x - 38)
            y = max(0, y - 6)
            draw.rectangle((x, y, x + 28, y + 19), fill=color)
            draw.text((x + 2, y), label, fill="white", font_size=15)

    for c in page.characters:
        if c.box:
            outline(c.box, "#3997bd", 0, 1)
    for line in page.lines:
        outline(line.box, "#00845a", 3, 2)
    for rank, block in enumerate(page.blocks, 1):
        outline(block.box, "#98375c", 7, 2, str(rank))


def extract(
    doc: pdf.PdfDocument,
    info: Document,
    number: int | None = None,
    config: RenderConfig | None = None,
    max_chars: int = 20000,
) -> tuple[Extraction, bytes]:
    if number is not None and not 1 <= number <= info.page_count:
        raise ProcessingError("page", "Page outside document.")
    if config and number is None:
        raise ProcessingError("overlay", "Choose one page for the overlay.")
    if not 1 <= max_chars <= 20000:
        raise ProcessingError("characters", "Choose a limit between 1 and 20000.")
    selected = (info.pages[number - 1],) if number else info.pages
    results = []
    remaining = max_chars
    for meta in selected:
        warnings: list[str] = []
        with closing(doc[meta.index]) as page:
            raw, bounded, chars = read_text(page, remaining)
            remaining -= len(chars)
            content = characterize(page, chars, warnings)
        if raw != bounded:
            warnings.append("bounded_text_differs")
        if any(c.map_error or c.char is None or c.text_index is None for c in chars):
            warnings.append("incomplete_mapping")
        if any(c.char and not c.char.isspace() and not c.box for c in chars):
            warnings.append("missing_character_geometry")
        lines = lines_for(meta, chars, warnings)
        blocks = blocks_for(meta, lines, warnings)
        source = sorted(blocks, key=lambda b: min(b.indices))
        results.append(
            PageText(
                meta,
                raw,
                bounded,
                chars,
                lines,
                blocks,
                [b.id for b in source],
                [b.id for b in blocks],
                content,
                warnings,
            )
        )
    evidence = None
    png = b""
    if config and number:
        evidence, png = render(
            doc, info, number, config, annotate=partial(annotate, results[0])
        )
    return Extraction(info, results, version("docproof"), evidence), png


def encode(result: Extraction, limit: int = 16_000_000) -> bytes:
    data = (
        json.dumps(
            asdict(result), sort_keys=True, separators=(",", ":"), allow_nan=False
        ).encode()
        + b"\n"
    )
    if len(data) > limit:
        raise ProcessingError("json", "Evidence exceeds JSON budget. Select one page.")
    return data
