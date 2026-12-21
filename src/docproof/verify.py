"""Verify a pinned recognition receipt against a local PDF and input crop."""

import argparse
import json
import resource
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter_ns

from .cli import publish
from .evidence import ProcessingError
from .ingestion import DEFAULT_LIMITS, read_source
from .math_evidence import encode
from .source_region import Record, Region, capture, digest, inspect_record, require
from .verification import FAILED, evaluate

BUDGET = 1500000


def failure(reason: str) -> Record:
    return dict(
        schema="verification-1",
        decision=FAILED,
        methods=dict.fromkeys(
            ["A", "B", "C", "D", "E", "strict", "all_review"], FAILED
        ),
        checks=dict(integrity=dict(version=1, status="FAILED", reason=reason)),
        action="Check source, receipt and crop identity before retrying",
    )


def limited(path: Path, n: int) -> bytes:
    require(path.is_file(), "regular file required")
    with path.open("rb") as f:
        data = f.read(n + 1)
    require(0 < len(data) <= n, "input budget")
    return data


def worker() -> None:
    source = Path.cwd() / "source.pdf"
    roots = [Path(sys.prefix).resolve(), Path(sys.base_prefix).resolve()]

    def audit(event: str, args: tuple[object, ...]) -> None:
        if event == "open" and isinstance(args[0], (str, bytes)):
            path = Path(
                args[0] if isinstance(args[0], str) else args[0].decode()
            ).resolve()
            if path != source and not any(path.is_relative_to(p) for p in roots):
                raise PermissionError("isolated verifier")

    sys.addaudithook(audit)
    try:
        with open("annotation.json"):
            pass
    except PermissionError:
        pass
    else:
        raise RuntimeError("audit failure")
    start = perf_counter_ns()
    raw = sys.stdin.buffer.read(131073)
    receipt, e = inspect_record(raw, sys.argv[2])
    spec = receipt["region"]
    times = {"receipt_and_parse": perf_counter_ns() - start}
    report: Record = {}
    before = perf_counter_ns()

    def accept(document: str, crop: bytes, region: Region) -> None:
        require(document == spec["document"], "document mismatch")
        masked = spec["quality"] == "MASKED"
        require(
            masked or digest(crop) == receipt["crop_sha256"], "crop replay mismatch"
        )
        times["source"] = perf_counter_ns() - before
        report.update(evaluate(region, e, times))
        report["checks"]["integrity"] = dict(
            version=1,
            status="INCONCLUSIVE" if masked else "SATISFIED",
            reason="Original rendering cannot reproduce isolated mask"
            if masked
            else "Pinned receipt, regenerated crop, source and math hashes agree",
        )
        if masked:
            report["unresolved"].append("integrity")

    capture(
        source, spec["page"], spec["pixels"], spec["border"], spec["quality"], accept
    )
    report.update(
        schema="verification-1",
        policy="native-1",
        receipt=receipt,
        receipt_sha256=digest(raw),
        isolation="installed interpreter and source only",
    )
    times["worker"] = perf_counter_ns() - start
    times["maxrss"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    payload = encode(report)
    require(len(payload) <= BUDGET, "report budget")
    sys.stdout.buffer.write(payload + b"\0" + encode(times))


def run(
    source: Path, receipt: Path, crop: Path, pin: str
) -> tuple[Record, dict[str, int]]:
    start = perf_counter_ns()
    stage = "invalid receipt or crop"
    try:
        raw = limited(receipt, 131072)
        require(digest(raw) == pin, "receipt digest")
        data = json.loads(raw)
        require(digest(limited(crop, 4_000_000)) == data["crop_sha256"], "crop digest")
        stage = "wrong source or unreadable document"
        pdf = read_source(source, DEFAULT_LIMITS)
        require(digest(pdf) == data["region"]["document"], "document digest")
        stage = "incompatible evidence or worker failure"
        with TemporaryDirectory() as tmp:
            (Path(tmp) / "source.pdf").write_bytes(pdf)
            proc = subprocess.run(
                [sys.executable, "-I", "-m", "docproof.verify", "--worker", pin],
                cwd=tmp,
                input=raw,
                capture_output=True,
                timeout=30,
                check=True,
            )
        report, measure = proc.stdout.split(b"\0")
        require(len(report) <= BUDGET, "report budget")
        timing: dict[str, int] = json.loads(measure)
        timing["wall"] = perf_counter_ns() - start
        return json.loads(report), timing
    except (
        ValueError,
        ProcessingError,
        TypeError,
        KeyError,
        RuntimeError,
        OSError,
        subprocess.SubprocessError,
    ):
        return failure(stage), {"wall": perf_counter_ns() - start}


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for key in ("source", "recognition", "crop"):
        p.add_argument("--" + key, type=Path, required=True)
    p.add_argument("--receipt-sha256", required=True)
    p.add_argument("--output", type=Path)
    a = p.parse_args()
    report, _ = run(a.source, a.recognition, a.crop, a.receipt_sha256)
    try:
        if a.output:
            publish(a.output, encode(report))
        else:
            sys.stdout.buffer.write(encode(report))
    except OSError:
        print("OUTPUT_ERROR", file=sys.stderr)
        return 2
    return int(report["decision"] == FAILED)


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--worker":
        worker()
    else:
        sys.exit(main())
