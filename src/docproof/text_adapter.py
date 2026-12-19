"""Native PDFium text adapter. No borrowed handle escapes the open page."""

import ctypes as ct
from contextlib import closing
from math import isfinite

import pypdfium2 as pdf
import pypdfium2.raw as api

from .evidence import Box, ProcessingError
from .text_models import Character, Content


def flag(value: int) -> bool | None:
    return {0: False, 1: True}.get(value)


def character(t: pdf.PdfTextPage, i: int) -> Character:
    warnings = []
    code = api.FPDFText_GetUnicode(t, i)
    char = chr(code) if 0 < code <= 0x10FFFF and not 0xD800 <= code <= 0xDFFF else None
    if char is None:
        warnings.append("no_unicode_scalar")
    generated = flag(api.FPDFText_IsGenerated(t, i))
    error = flag(api.FPDFText_HasUnicodeMapError(t, i))
    if error is not False:
        warnings.append("unicode_error" if error else "mapping_status_unknown")
    idx = api.FPDFText_GetTextIndexFromCharIndex(t, i)
    if idx < 0 or api.FPDFText_GetCharIndexFromTextIndex(t, idx) != i:
        warnings.append("index_unmapped")
        idx = -1
    box: Box | None = None
    try:
        b = t.get_charbox(i)
        if all(map(isfinite, b)) and b[2] > b[0] and b[3] > b[1]:
            box = b
    except pdf.PdfiumError:
        pass
    if box is None:
        warnings.append("no_ink_box")
    x, y = ct.c_double(), ct.c_double()
    origin = None
    if api.FPDFText_GetCharOrigin(t, i, ct.byref(x), ct.byref(y)) and isfinite(
        x.value + y.value
    ):
        origin = (x.value, y.value)
    font = None
    size = api.FPDFText_GetFontSize(t, i)
    angle = api.FPDFText_GetCharAngle(t, i)
    obj = api.FPDFText_GetTextObject(t, i)
    mode = api.FPDFTextObj_GetTextRenderMode(obj) if obj else -1
    if mode in (3, 7):
        warnings.append("nonpainting_text")
    if obj:
        flags = ct.c_int()
        buf = ct.create_string_buffer(256)
        n = api.FPDFText_GetFontInfo(t, i, buf, len(buf), ct.byref(flags))
        if 0 < n <= len(buf):
            font = buf.value.decode("utf8", "replace") or None
        if not font:
            warnings.append("font_unavailable")
    return Character(
        i,
        idx if idx >= 0 else None,
        code or None,
        char,
        box,
        origin,
        font,
        size if obj and isfinite(size) and size > 0 else None,
        angle if obj and isfinite(angle) and angle >= 0 else None,
        generated,
        error,
        mode if mode >= 0 else None,
        tuple(warnings),
    )


def read_text(page: pdf.PdfPage, budget: int) -> tuple[str, str, list[Character]]:
    with closing(page.get_textpage()) as t:
        n = t.count_chars()
        if n > budget:
            raise ProcessingError(
                "characters", "Character budget exceeded. Select one page."
            )
        raw = t.get_text_range(errors="surrogatepass") if n else ""
        bounded = t.get_text_bounded(errors="surrogatepass")
        return raw, bounded, [character(t, i) for i in range(n)]


def characterize(
    page: pdf.PdfPage, chars: list[Character], warnings: list[str]
) -> Content:
    left, bottom, right, top = page.get_bbox()

    def area(box: Box) -> float:
        x, y, r, t = box
        return max(0, min(right, r) - max(left, x)) * max(
            0, min(top, t) - max(bottom, y)
        )

    text = images = vectors = other = 0
    image_area = 0.0
    for i, obj in enumerate(page.get_objects(max_depth=1)):
        if i >= 5000:
            raise ProcessingError("objects", "Page object limit exceeded.")
        if obj.type == api.FPDF_PAGEOBJ_TEXT:
            text += 1
        elif obj.type == api.FPDF_PAGEOBJ_IMAGE:
            images += 1
            try:
                image_area += area(obj.get_bounds())
            except pdf.PdfiumError:
                warnings.append("image_bounds_unknown")
        elif obj.type in (api.FPDF_PAGEOBJ_PATH, api.FPDF_PAGEOBJ_SHADING):
            vectors += 1
        else:
            other += 1
    usable = sum(
        1
        for c in chars
        if c.char and not c.char.isspace() and c.map_error is False and not c.generated
    )
    if other or (text and not usable) or any(c.render_mode in (3, 7) for c in chars):
        kind = "UNCERTAIN"
        warnings.append("ambiguous_objects_or_nonpainting_text")
    elif usable:
        kind = "MIXED_CONTENT" if images else "TEXT_DOMINANT"
    elif images:
        kind = "IMAGE_ONLY_CANDIDATE"
    elif vectors:
        kind = "GRAPHICS_ONLY_CANDIDATE"
    else:
        kind = "BLANK_CANDIDATE"
    full = (right - left) * (top - bottom)
    return Content(
        kind,
        len(chars),
        usable,
        text,
        images,
        vectors,
        other,
        sum(area(c.box) for c in chars if c.box) / full,
        image_area / full,
    )
