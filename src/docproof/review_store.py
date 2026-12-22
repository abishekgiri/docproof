"""Bounded local evidence packages and versioned reviewer decisions."""

import fcntl
import json
import os
import re
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import Any

from .cli import publish
from .evidence import Page
from .ingestion import DEFAULT_LIMITS, read_source
from .math_evidence import Evidence, convert, encode, parse
from .math_localization import Shape
from .source_region import Observation, Record, Region, digest, require
from .text_models import Character
from .verification import BAD, FAILED, evaluate
from .verify import limited, run

CONFIRMED = {"HUMAN_CONFIRMED", "CORRECTED_AND_CONFIRMED"}
ACTIONS = {
    "start": "IN_REVIEW",
    "propose": "CORRECTION_PROPOSED",
    "defer": "DEFERRED",
    "unresolved": "UNRESOLVED",
    "confirm": "HUMAN_CONFIRMED",
}
BUDGET = 48_000_000
VERSION = "review-1.0/native-1/region-1.1/math-1"
SAFE = r"[a-zA-Z0-9][a-zA-Z0-9_-]{0,47}"


def read(path: Path, size: int) -> bytes:
    require(not path.is_symlink(), "Symbolic link rejected")
    return limited(path, size)


def obj(data: bytes) -> Record:
    def unique(pairs: list[tuple[str, Any]]) -> Record:
        result = dict(pairs)
        require(len(pairs) == len(result), "Duplicate key")
        return result

    d: Record = json.loads(data.decode("utf8"), object_pairs_hook=unique)
    require(isinstance(d, dict), "Object required")
    return d


def preview(raw: str, kind: str) -> Evidence:
    require(isinstance(raw, str) and len(raw) <= 4096, "Expression limit")
    return convert(parse(raw, block=kind == "display"))


def native(command: str, source: Path, page: int) -> tuple[bytes, bytes]:
    args = [
        sys.executable,
        "-I",
        "-m",
        "docproof.worker",
        command,
        str(source),
        "--page",
        str(page),
        "--output",
        "internal",
    ]
    result = subprocess.run(args, capture_output=True, timeout=30, check=True)
    data, _, png = result.stdout.partition(b"\0")
    return data, png


def classify(report: Record) -> tuple[int, list[str]]:
    checks = report["checks"]
    source = report["source"]
    flags = []
    for k in ("inventory", "order", "spatial"):
        if checks[k]["status"] == "MISMATCH":
            flags.append(k)
    if source["boundary"]:
        flags.append("boundary")
    if source["issues"]:
        flags.append("quality")
    if not report["receipt"]["recognition"]["raw"]:
        flags.append("missing")
    if (
        checks["syntax"]["status"] != "SATISFIED"
        or checks["scope"]["status"] == "UNSUPPORTED"
    ):
        flags.append("unsupported")
    for s in source["boundary"]:
        if any(t in s for t in ("TRUNCATION", "partial", "clipped")):
            flags.append("truncation")
        if any(t in s for t in ("CONTAMINATION", "contaminating", "nearby")):
            flags.append("contamination")
    priority = (
        1
        if report["decision"] == BAD
        else 2
        if set(flags)
        & {"quality", "missing", "boundary", "order", "inventory", "spatial"}
        else 3
        if flags
        else 4
    )
    return priority, sorted(set(flags))


def prepare(source: Path, evidence: Path, out: Path, simulation: bool = False) -> None:
    """Only accept producer-authored plans and replay each actual crop."""
    index = obj(read(evidence / "index.json", 262144))
    pdf = read_source(source, DEFAULT_LIMITS)
    sha = digest(pdf)
    require(index["document"] == sha and index["schema"] == "plan-1", "Wrong document")
    require(
        isinstance(index["items"], list)
        and len(index["items"]) <= 60
        and bool(index["items"] or index["gaps"]),
        "Candidate limit",
    )
    out.mkdir(parents=True, exist_ok=False, mode=0o700)
    assets: Record = {}
    total = 0

    def save(name: str, data: bytes) -> None:
        nonlocal total
        total += len(data)
        require(total <= BUDGET, "Package budget")
        publish(out / name, data)
        assets[name] = digest(data)

    save("source.pdf", pdf)
    pages = []
    number = 1
    while True:
        text, _ = native("extract", out / "source.pdf", number)
        result = obj(text)
        require(result["document"]["sha256"] == sha, "Text identity")
        page = result["pages"][0]
        frame, png = native("render", out / "source.pdf", number)
        require(obj(frame)["png_sha256"] == digest(png), "Image identity")
        save(f"page-{number}.png", png)
        save(f"text-{number}.json", text)
        pages.append(
            dict(meta=page["page"], content=page["content"], warnings=page["warnings"])
        )
        if number == result["document"]["page_count"]:
            break
        number += 1
    entries: Record = {}
    for item in index["items"]:
        key = item["id"]
        require(bool(re.fullmatch(SAFE, key)) and key not in entries, "Candidate ID")
        folder = evidence / key
        require(
            not folder.is_symlink() and item["kind"] in ("inline", "display"),
            "Candidate path",
        )
        data = read(folder / "receipt.json", 131072)
        crop = read(folder / "crop.png", 4_000_000)
        require(digest(data) == item["pin"], "Receipt pin")
        save(key + ".receipt", data)
        save(key + ".png", crop)
        r, _ = run(
            out / "source.pdf",
            out / (key + ".receipt"),
            out / (key + ".png"),
            item["pin"],
        )
        require(r["decision"] != FAILED, "Reproduction failed")
        if "report" in item:
            require(item["report"] == digest(encode(r)), "Stale report")
        save(key + ".json", encode(r))
        receipt = r["receipt"]
        spec = receipt["region"]
        raw = receipt["recognition"]["raw"]
        priority, flags = classify(r)
        save(key + ".math", encode(preview(raw, item["kind"]).record()))
        entries[key] = dict(
            page=spec["page"],
            kind=item["kind"],
            raw=raw,
            provider=receipt["recognition"]["model"],
            region=receipt["region_id"],
            pixels=spec["pixels"],
            box=r["source"]["box"],
            crop=receipt["crop_sha256"],
            machine=r["decision"],
            priority=priority,
            flags=flags,
            initial="NOT_REVIEWED",
        )
    manifest = dict(
        schema=VERSION,
        document=sha,
        filename=source.name,
        pages=pages,
        items=entries,
        assets=assets,
        simulation=simulation,
        title=index["title"],
        flow=index.get("flow", []),
        gaps=index["gaps"],
        origin=index["origin"],
    )
    require(
        isinstance(manifest["gaps"], list)
        and all(isinstance(g, str) for g in manifest["gaps"]),
        "Gaps",
    )
    require(bool(manifest["flow"] or manifest["gaps"]), "Missing page accounting")
    payload = encode(manifest)
    require(len(payload) <= 1_000_000, "Manifest limit")
    publish(out / "manifest.json", payload)
    publish(out / "events.json", encode(dict(manifest=digest(payload), events=[])))


def package(path: Path) -> Record:
    data = read(path, 1_000_000)
    deck = obj(data)
    require(
        deck["schema"] == VERSION
        and isinstance(deck["items"], dict)
        and len(deck["items"]) <= 60
        and bool(deck["items"] or deck["gaps"])
        and 0 < len(deck["pages"]) <= 20,
        "Manifest schema",
    )
    files = {"source.pdf"}
    for i in range(1, len(deck["pages"]) + 1):
        files.update({f"page-{i}.png", f"text-{i}.json"})
    for key in deck["items"]:
        require(bool(re.fullmatch(SAFE, key)), "Unsafe identifier")
        files.update(key + ext for ext in (".receipt", ".png", ".json", ".math"))
    require(
        files == set(deck["assets"])
        and deck["document"] == deck["assets"]["source.pdf"],
        "Linkage",
    )
    remaining = BUDGET
    for name in files:
        content = read(path.parent / name, remaining)
        remaining -= len(content)
        require(digest(content) == deck["assets"][name], "Changed evidence")
    sources = {}
    for key, item in deck["items"].items():
        require(
            type(item["page"]) is int
            and item["kind"] in ("display", "inline")
            and type(item["priority"]) is int,
            "Invalid metadata",
        )
        content = read(path.parent / (key + ".json"), 1_500_000)
        require(digest(content) == deck["assets"][key + ".json"], "Changed report")
        report = obj(content)
        receipt = report["receipt"]
        require(
            receipt["region"]["document"] == deck["document"]
            and receipt["recognition"]["raw"] == item["raw"]
            and receipt["region_id"] == item["region"]
            and receipt["region"]["page"] == item["page"]
            and receipt["crop_sha256"] == deck["assets"][key + ".png"] == item["crop"]
            and report["decision"] == item["machine"],
            "Inconsistent receipt",
        )
        sources[key] = report["source"]
    deck["_sources"] = sources
    deck["pin"] = digest(data)
    return deck


def revision(item: Record, previous: Record, action: str, raw: str) -> str:
    require(action in ACTIONS and isinstance(raw, str) and len(raw) <= 4096, "Action")
    current = previous.get("raw", item["raw"])
    if action == "confirm":
        require(raw == current, "Save a proposal before confirming changes")
        require(bool(preview(raw, item["kind"]).validation), "Invalid math")
        return "HUMAN_CONFIRMED" if raw == item["raw"] else "CORRECTED_AND_CONFIRMED"
    if action == "propose":
        require(bool(preview(raw, item["kind"]).validation), "Invalid proposal")
    elif action == "start":
        require(raw == current, "Start from current version")
    return ACTIONS[action]


def event(
    deck: Record,
    events: list[Record],
    key: str,
    raw: str,
    action: str,
    alias: str,
    note: str,
    when: str,
    condition: str,
    metrics: Record,
) -> Record:
    require(
        isinstance(alias, str) and 0 < len(alias.strip()) <= 64 and len(note) <= 1024,
        "Review details",
    )
    require(condition in ("baseline", "assisted"), "Study condition")
    require(
        set(metrics) == {"elapsed_ms", "active_ms", "inspections", "edits"}
        and all(type(v) is int and 0 <= v <= 86400000 for v in metrics.values())
        and metrics["active_ms"] <= metrics["elapsed_ms"],
        "Timing",
    )
    require(datetime.fromisoformat(when).tzinfo is not None, "Timestamp")
    item = deck["items"][key]
    previous = next((e for e in reversed(events) if e["key"] == key), {})
    status = revision(item, previous, action, raw)
    representation = preview(raw, item["kind"])
    recheck = None
    if raw != item["raw"] and representation.validation:
        src = deck["_sources"][key]
        observations = [
            Observation(**{**o, "native": Character(**o["native"])})
            for o in src["observations"]
        ]
        source = Region(
            **{
                **src,
                "page": Page(**src["page"]),
                "observations": observations,
                "objects": [Shape(**m) for m in src["objects"]],
            }
        )
        result = evaluate(source, representation, {})
        recheck = dict(
            decision=result["decision"],
            checks={k: c["status"] for k, c in result["checks"].items()},
        )
    record = dict(
        recheck=recheck,
        document=deck["document"],
        manifest=deck["pin"],
        key=key,
        region=item["region"],
        original=item["raw"],
        before=previous.get("raw", item["raw"]),
        raw=raw,
        action=action,
        status=status,
        alias=alias,
        note=note,
        when=when,
        prior=previous.get("id"),
        parent=events[-1]["id"] if events else deck["pin"],
        simulation=deck["simulation"],
        mathml=representation.xml,
        version=VERSION,
        condition=condition,
        metrics=metrics,
    )
    return dict(record, id=digest(encode(record)))


def history(path: Path, deck: Record) -> list[Record]:
    state = obj(read(path.parent / "events.json", 8_000_000))
    require(
        state["manifest"] == deck["pin"]
        and isinstance(state["events"], list)
        and len(state["events"]) <= 500,
        "Stale ledger",
    )
    entries: list[Record] = []
    for e in state["events"]:
        rebuilt = event(
            deck,
            entries,
            *(
                e[k]
                for k in (
                    "key",
                    "raw",
                    "action",
                    "alias",
                    "note",
                    "when",
                    "condition",
                    "metrics",
                )
            ),
        )
        require(encode(rebuilt) == encode(e), "Invalid review chain")
        entries.append(e)
    return entries


def append(
    path: Path,
    head: str,
    key: str,
    raw: str,
    action: str,
    alias: str,
    note: str,
    condition: str,
    metrics: Record,
    when: str | None = None,
) -> Record:
    with path.open("rb") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        deck = package(path)
        events = history(path, deck)
        require(head == (events[-1]["id"] if events else deck["pin"]), "Stale tab")
        require(when is None or deck["simulation"], "Clock override")
        entry = event(
            deck,
            events,
            key,
            raw,
            action,
            alias,
            note,
            when or datetime.now(UTC).isoformat(),
            condition,
            metrics,
        )
        payload = encode(dict(manifest=deck["pin"], events=[*events, entry]))
        require(len(payload) <= 8_000_000 and len(events) < 500, "Ledger limit")
        with NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
            tmp.write(payload)
            tmp.flush()
            os.fsync(tmp.fileno())
        os.replace(tmp.name, path.parent / "events.json")
        return entry
