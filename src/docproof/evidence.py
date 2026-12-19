"""Schema 1.0. All boxes use increasing coordinates in their own space."""

import json
from dataclasses import asdict, dataclass

type Box = tuple[float, float, float, float]


class ProcessingError(Exception):
    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code


@dataclass(frozen=True)
class Limits:
    max_bytes: int = 20_000_000
    max_pages: int = 20


@dataclass(frozen=True)
class RenderConfig:
    dpi: int = 144
    max_pixels: int = 16_000_000


@dataclass(frozen=True)
class Page:
    index: int
    number: int
    width: float
    height: float
    rotation_clockwise: int
    media_box: Box
    crop_box: Box
    visible_box: Box
    units: str = "PDF canvas units (normally points)"


@dataclass(frozen=True)
class Document:
    filename: str
    size_bytes: int
    sha256: str
    page_count: int
    pages: tuple[Page, ...]
    pypdfium2: str
    pdfium: str
    schema_version: str = "1.0"


@dataclass(frozen=True)
class Coordinates:
    top_left_pdf: tuple[float, float]
    top_right_pdf: tuple[float, float]
    bottom_left_pdf: tuple[float, float]


@dataclass(frozen=True)
class Rendered:
    document: Document
    page_number: int
    config: RenderConfig
    scale: float
    width_px: int
    height_px: int
    coordinates: Coordinates
    png_sha256: str
    schema_version: str = "1.0"


def serialize(record: Document | Rendered) -> str:
    return json.dumps(asdict(record), sort_keys=True, indent=2, allow_nan=False) + "\n"
