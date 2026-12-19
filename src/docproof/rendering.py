"""Render one displayed page. Use PDFium's actual device mapping."""

from collections.abc import Callable
from contextlib import closing
from hashlib import sha256
from io import BytesIO
from itertools import product
from math import ceil

import pypdfium2 as pdf
from PIL.Image import Image

from .evidence import (
    Box,
    Coordinates,
    Document,
    ProcessingError,
    RenderConfig,
    Rendered,
)

DEFAULT_CONFIG = RenderConfig()


def pixel_box(
    mapping: pdf.PdfPosConv, box: Box, width: int, height: int
) -> tuple[int, int, int, int]:
    """Nearest device edges for debug overlays, not subpixel crop bounds."""
    xs, ys = zip(
        *(mapping.to_bitmap(x, y) for x, y in product(box[::2], box[1::2])), strict=True
    )
    left, top, right, bottom = (
        max(0, min(xs)),
        max(0, min(ys)),
        min(width, max(xs)),
        min(height, max(ys)),
    )
    if left >= right or top >= bottom:
        raise ProcessingError("box", "No visible area.")
    return left, top, right, bottom


def render(
    doc: pdf.PdfDocument,
    info: Document,
    number: int,
    config: RenderConfig = DEFAULT_CONFIG,
    *,
    annotate: Callable[[Image, pdf.PdfPosConv], None] | None = None,
) -> tuple[Rendered, bytes]:
    if not 1 <= number <= info.page_count:
        raise ProcessingError("page", f"Choose page 1 through {info.page_count}.")
    if not 1 <= config.dpi <= 600 or not 1 <= config.max_pixels <= 64_000_000:
        raise ProcessingError("scale", "Use 1–600 DPI and 1–64000000 pixels.")
    scale = config.dpi / 72
    meta = info.pages[number - 1]
    w, h = ceil(meta.width * scale), ceil(meta.height * scale)
    if max(w, h) > 16384 or w * h > config.max_pixels:
        raise ProcessingError("pixels", "Page too large. Reduce DPI.")
    with (
        closing(doc[meta.index]) as page,
        closing(page.render(scale=scale, may_draw_forms=False)) as bitmap,
    ):
        if (bitmap.width, bitmap.height) != (w, h):
            raise ProcessingError("dimensions", "Unexpected raster dimensions.")
        mapping = bitmap.get_posconv(page)
        coords = Coordinates(
            mapping.to_page(0, 0), mapping.to_page(w, 0), mapping.to_page(0, h)
        )
        with bitmap.to_pil() as image, BytesIO() as buffer:
            if annotate:
                annotate(image, mapping)
            image.save(buffer, format="PNG", dpi=(config.dpi, config.dpi))
            data = buffer.getvalue()
    return Rendered(
        info, number, config, scale, w, h, coords, sha256(data).hexdigest()
    ), data
