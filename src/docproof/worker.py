"""Private child protocol: JSON, then NUL and PNG for a render."""

import sys

from .cli import arguments
from .evidence import Limits, ProcessingError, RenderConfig, serialize
from .ingestion import ingest
from .rendering import render


def run() -> None:
    args = arguments()
    try:
        with ingest(args.source, Limits(args.max_bytes, args.max_pages)) as (doc, info):
            if args.command == "render":
                evidence, png = render(
                    doc, info, args.page, RenderConfig(args.dpi, args.max_pixels)
                )
                output = serialize(evidence).encode() + b"\0" + png
            else:
                output = serialize(info).encode()
        sys.stdout.buffer.write(output)
    except ProcessingError as exc:
        sys.exit(f"error: [{exc.code}] {exc}")
    except (ValueError, OverflowError, MemoryError, OSError, RuntimeError, IndexError):
        sys.exit("error: Unable to process PDF safely.")


if __name__ == "__main__":
    run()
