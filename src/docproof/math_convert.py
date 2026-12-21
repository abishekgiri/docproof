"""Local conversion CLI. No TeX runtime."""

import argparse
import json
import os
import sys
from pathlib import Path

from .cli import publish
from .math_evidence import convert, encode, parse, recognition


def read(path: Path, size: int = 16384) -> str:
    if not path.is_file():
        raise ValueError("Expected file")
    with path.open("rb") as f:
        data = f.read(size + 1)
    if len(data) > size:
        raise ValueError("File limit")
    return data.decode()


def output(data: object, path: Path | None) -> None:
    payload = encode(data)
    if path:
        publish(path, payload)
    else:
        sys.stdout.buffer.write(payload)


def check_depth(data: object, depth: int = 0) -> None:
    if depth > 24:
        raise ValueError("Excessive metadata nesting")
    if isinstance(data, dict):
        for value in data.values():
            check_depth(value, depth + 1)
    elif isinstance(data, list):
        for value in data:
            check_depth(value, depth + 1)


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    sources = p.add_mutually_exclusive_group(required=True)
    sources.add_argument("--latex")
    sources.add_argument("--input", type=Path)
    sources.add_argument("--recognition", type=Path)
    p.add_argument("--output", type=Path)
    p.add_argument("--mathml-output", type=Path)
    p.add_argument("--display", action="store_true")
    a = p.parse_args()
    try:
        paths = [x for x in (a.output, a.mathml_output) if x]
        if any(os.path.lexists(x) for x in paths) or len(
            {x.resolve() for x in paths}
        ) != len(paths):
            raise ValueError("Output conflict")
        if a.recognition:
            data = json.loads(read(a.recognition, 262144))
            if not isinstance(data, dict):
                raise ValueError("Invalid record")
            check_depth(data)
            e = recognition(data, a.display)
        else:
            e = parse(read(a.input) if a.input else a.latex, block=a.display)
        e = convert(e)
        output(e.record(), a.output)
        if e.xml and a.mathml_output:
            publish(a.mathml_output, e.xml.encode())
        return 1 if e.error else 0
    except (ValueError, OSError, RecursionError, RuntimeError):
        print("INPUT_OR_OUTPUT_ERROR", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
