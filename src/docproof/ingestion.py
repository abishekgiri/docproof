"""Read once and keep all PDFium handles inside the processing scope."""

import math
from collections.abc import Iterator
from contextlib import closing, contextmanager
from hashlib import sha256
from importlib.metadata import version
from pathlib import Path

import pypdfium2 as pdf
import pypdfium2.raw as raw

from .evidence import Document, Limits, Page, ProcessingError

DEFAULT_LIMITS = Limits()


def read_source(path: Path, limits: Limits) -> bytes:
    if not 1 <= limits.max_bytes <= 2**31 - 1 or not 1 <= limits.max_pages <= 10000:
        raise ProcessingError("limits", "Invalid byte or page limit.")
    try:
        if not path.exists():
            raise ProcessingError("missing", "Input does not exist.")
        if not path.is_file():
            raise ProcessingError("file", "Expected a regular file.")
        if path.suffix.lower() != ".pdf":
            raise ProcessingError("extension", "Expected a .pdf extension.")
        with path.open("rb") as source:
            data = source.read(limits.max_bytes + 1)
    except OSError as exc:
        raise ProcessingError("read", "Cannot read input file.") from exc
    if len(data) > limits.max_bytes:
        raise ProcessingError("size", f"Input exceeds {limits.max_bytes} bytes.")
    if not data:
        raise ProcessingError("empty", "Empty file.")
    if not data.startswith(b"%PDF-") or not data.rstrip().endswith(b"%%EOF"):
        raise ProcessingError("format", "Missing PDF header or end marker.")
    return data


def describe(page: pdf.PdfPage, index: int) -> Page:
    width, height = page.get_size()
    boxes = page.get_mediabox(), page.get_cropbox(), page.get_bbox()
    for x0, y0, x1, y1 in boxes:
        if not (
            math.isfinite(x1 - x0) and math.isfinite(y1 - y0) and x1 > x0 and y1 > y0
        ):
            raise ProcessingError("geometry", "Invalid page boundary.")
    if not (width > 0 and height > 0 and math.isfinite(width + height)):
        raise ProcessingError("geometry", "Invalid page dimensions.")
    return Page(index, index + 1, width, height, page.get_rotation(), *boxes)


@contextmanager
def ingest(
    path: Path, limits: Limits = DEFAULT_LIMITS
) -> Iterator[tuple[pdf.PdfDocument, Document]]:
    data = read_source(path, limits)
    try:
        with closing(pdf.PdfDocument(data)) as doc:
            if raw.FPDF_GetSecurityHandlerRevision(doc) >= 0:
                raise ProcessingError("encrypted", "Encrypted PDFs are unsupported.")
            count = len(doc)
            if not 1 <= count <= limits.max_pages:
                raise ProcessingError(
                    "pages", f"Expected 1 to {limits.max_pages} pages."
                )
            pages = []
            for index in range(count):
                with closing(doc[index]) as page:
                    pages.append(describe(page, index))
            yield (
                doc,
                Document(
                    path.name,
                    len(data),
                    sha256(data).hexdigest(),
                    count,
                    tuple(pages),
                    version("pypdfium2"),
                    str(pdf.PDFIUM_INFO),
                ),
            )
    except pdf.PdfiumError as exc:
        if exc.err_code == raw.FPDF_ERR_PASSWORD:
            raise ProcessingError("encrypted", "Password-protected PDF.") from exc
        raise ProcessingError("parser", "Damaged or unsupported PDF.") from exc
