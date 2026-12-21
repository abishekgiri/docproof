"""Opt-in real CPU inference check using the development m=12 crop."""

import sys
from contextlib import closing
from pathlib import Path

from docproof.recognize import SUCCESS, Local, serialize

if __name__ == "__main__":
    with closing(Local()) as worker:
        result = worker.run(Path(sys.argv[1]))
        if (
            result["status"] != SUCCESS
            or not result["raw"]
            or result["token_ids"][-1] != 2
        ):
            sys.exit("Real inference failed: " + result["status"])
        sys.stdout.buffer.write(serialize(result))
