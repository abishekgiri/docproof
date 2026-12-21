"""Compare two local notation files without assessing source fidelity."""

import argparse
import sys
from pathlib import Path

from .math_convert import output, read
from .math_evidence import compare, parse


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    p.add_argument("--reference", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    p.add_argument("--output", type=Path)
    args = p.parse_args()
    try:
        a, b = parse(read(args.reference)), parse(read(args.candidate))
        result = compare(a, b)
        output(
            {**result, "reference": a.record(), "candidate": b.record()}, args.output
        )
        return 1 if a.error or b.error else 0
    except (ValueError, OSError, RuntimeError):
        print("INPUT_OR_OUTPUT_ERROR", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
