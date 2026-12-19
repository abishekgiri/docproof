"""CLI parent owns output publication. Native calls run in a child process."""

import argparse
import os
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
            "Inspect local PDFs or render a single page. "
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
        if name == "render":
            sub.add_argument(
                "--page", type=int, required=True, help="One-based page number"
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
        if args.command == "render":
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
