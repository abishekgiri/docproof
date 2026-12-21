"""CLI parent owns output publication. Native calls run in a child process."""

import argparse
import base64
import json
import os
import re
import subprocess
import sys
from importlib.metadata import version
from pathlib import Path
from tempfile import NamedTemporaryFile

from .evidence import Limits, RenderConfig


def arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="docproof",
        description=(
            "Inspect, extract text or render local PDFs. "
            "Mathematical recognition and verification are not implemented."
        ),
        allow_abbrev=False,
    )
    parser.add_argument(
        "--version", action="version", version=f"%(prog)s {version('docproof')}"
    )
    commands = parser.add_subparsers(dest="command")
    for name, description in (
        ("inspect", "Report document and page metadata as JSON."),
        ("extract", "Summarize text or write full JSON with --output."),
        ("localize", "Locate mathematical candidates without recognition."),
        ("render", "Save a PNG and print render evidence as JSON."),
    ):
        sub = commands.add_parser(name, help=description, allow_abbrev=False)
        sub.add_argument("source", type=Path)
        sub.add_argument("--max-bytes", type=int, default=Limits.max_bytes)
        sub.add_argument("--max-pages", type=int, default=Limits.max_pages)
        sub.add_argument(
            "--output",
            type=Path,
            required=name == "render",
            help="New output file. Existing files are never replaced.",
        )
        if name == "localize":
            sub.add_argument(
                "--crops-dir", type=Path, help="New directory for PNG crops"
            )
            sub.add_argument(
                "--detector",
                choices=[
                    "combined",
                    "combined-v2",
                    "baseline",
                    "symbols",
                    "typography",
                    "spatial",
                ],
                default="combined",
            )
            policy = sub.add_mutually_exclusive_group()
            policy.add_argument(
                "--padding", type=int, default=10, help="Pixel padding per edge"
            )
            policy.add_argument(
                "--adaptive",
                action="store_true",
                help="Use adaptive-v1 margins with combined detectors",
            )
            sub.add_argument("--max-candidates", type=int, default=100)
        if name in ("extract", "localize"):
            sub.add_argument(
                "--overlay", type=Path, help="New annotated PNG (requires --page)"
            )
            sub.add_argument("--max-chars", type=int, default=20000)
        if name in ("render", "extract", "localize"):
            sub.add_argument(
                "--page",
                type=int,
                required=name == "render",
                help="One-based page number",
            )
            sub.add_argument("--dpi", type=int, default=RenderConfig.dpi)
            sub.add_argument("--max-pixels", type=int, default=RenderConfig.max_pixels)
    args = parser.parse_args()
    if not args.command:
        parser.print_help()
        parser.exit()
    return args


def publish(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=path.parent) as temp:
        temp.write(data)
        temp.flush()
        os.link(temp.name, path)


def main() -> None:
    args = arguments()
    try:
        if args.command in ("extract", "localize"):
            paths = [p for p in (args.output, args.overlay) if p]
            if args.command == "localize" and args.crops_dir:
                if any(args.crops_dir.resolve() in p.resolve().parents for p in paths):
                    sys.exit("error: Choose separate report and crop paths.")
                paths.append(args.crops_dir)
            if any(os.path.lexists(p) for p in paths) or len(
                {p.resolve() for p in paths}
            ) != len(paths):
                raise FileExistsError
        result = subprocess.run(
            [sys.executable, "-I", "-m", "docproof.worker", *sys.argv[1:]],
            stdout=subprocess.PIPE,
            stdin=subprocess.DEVNULL,
            env={},
            timeout=30,
            check=False,
        )
        if result.returncode:
            if result.returncode != 1:
                sys.exit("error: PDF worker stopped unexpectedly.")
            sys.exit(1)
        if args.command == "localize":
            report, _, payload = result.stdout.partition(b"\0")
            images = json.loads(payload)
            if args.overlay:
                publish(args.overlay, base64.b64decode(images.pop("overlay")))
            if args.crops_dir:
                args.crops_dir.mkdir(parents=True, exist_ok=False)
                for key, data in images.items():
                    if not re.fullmatch(r"p[0-9]+-c[0-9]+", key):
                        sys.exit("error: Invalid image identifier.")
                    publish(args.crops_dir / (key + ".png"), base64.b64decode(data))
            if args.output:
                publish(args.output, report)
            else:
                sys.stdout.buffer.write(report)
        elif args.command == "extract":
            report, separator, png = result.stdout.partition(b"\0")
            if args.overlay:
                if not separator or not png:
                    sys.exit("error: Incomplete overlay.")
                publish(args.overlay, png)
            if args.output:
                publish(args.output, report)
            else:
                sys.stdout.buffer.write(report)
        elif args.command == "render":
            report, separator, png = result.stdout.partition(b"\0")
            if not separator or not png:
                sys.exit("error: Incomplete page render.")
            publish(args.output, png)
            sys.stdout.buffer.write(report)
        elif args.output:
            publish(args.output, result.stdout)
        else:
            sys.stdout.buffer.write(result.stdout)
    except FileExistsError:
        sys.exit("error: Output already exists. Choose a new path.")
    except subprocess.TimeoutExpired:
        sys.exit("error: PDF processing exceeded 30 seconds.")
    except OSError:
        sys.exit("error: Cannot run worker or write output. Check permissions.")
