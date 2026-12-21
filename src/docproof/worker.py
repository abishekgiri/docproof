"""Private child protocol: JSON, then NUL and PNG for a render."""

import json
import sys

from .adaptive import experiment
from .cli import arguments
from .evidence import Limits, ProcessingError, RenderConfig, serialize
from .extraction import encode, extract
from .ingestion import ingest
from .math_crops import Options, localize
from .rendering import render


def run() -> None:
    args = arguments()
    try:
        with ingest(args.source, Limits(args.max_bytes, args.max_pages)) as (doc, info):
            if args.command == "localize":
                opts = Options(
                    args.detector,
                    args.padding,
                    bool(args.overlay),
                    bool(args.crops_dir),
                    args.max_candidates,
                    args.max_chars,
                    args.dpi,
                    args.max_pixels,
                )
                if args.adaptive or args.detector == "combined-v2":
                    output = experiment(
                        doc, info, args.page, opts, bool(args.output), args.adaptive
                    )
                else:
                    output = localize(doc, info, args.page, opts, bool(args.output))
            elif args.command == "extract":
                config = (
                    RenderConfig(args.dpi, args.max_pixels) if args.overlay else None
                )
                result, image = extract(doc, info, args.page, config, args.max_chars)
                report = encode(result)
                if not args.output:
                    report = (
                        json.dumps(
                            {
                                "schema_version": result.schema_version,
                                "sha256": info.sha256,
                                "pages": len(result.pages),
                                "characters": sum(
                                    len(p.characters) for p in result.pages
                                ),
                                "blocks": sum(len(p.blocks) for p in result.pages),
                                "detail": "Use --output for full evidence.",
                            }
                        ).encode()
                        + b"\n"
                    )
                output = report + b"\0" + image
            elif args.command == "render":
                evidence, png = render(
                    doc, info, args.page, RenderConfig(args.dpi, args.max_pixels)
                )
                output = serialize(evidence).encode() + b"\0" + png
            else:
                output = serialize(info).encode()
        sys.stdout.buffer.write(output)
    except ProcessingError as exc:
        sys.exit(f"error: [{exc.code}] {exc}")
    except (
        AssertionError,
        ValueError,
        OverflowError,
        MemoryError,
        OSError,
        RuntimeError,
        IndexError,
    ):
        sys.exit("error: Unable to process PDF safely.")


if __name__ == "__main__":
    run()
