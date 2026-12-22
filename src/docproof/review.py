"""Single-user, local DocProof research review."""

import argparse
import secrets
import subprocess
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qsl, urlsplit

from .evidence import ProcessingError
from .math_evidence import encode
from .review_export import coverage, export, mapping
from .review_store import append, history, package, prepare, preview
from .review_ui import METRICS, screen
from .source_region import Record, require

ERRORS = (
    ValueError,
    TypeError,
    KeyError,
    IndexError,
    AttributeError,
    OSError,
    RuntimeError,
    OverflowError,
    ProcessingError,
    subprocess.SubprocessError,
)


def fields(s: str) -> dict[str, str]:
    pairs = parse_qsl(s, keep_blank_values=True, errors="strict", max_num_fields=18)
    require(len(dict(pairs)) == len(pairs), "Repeated field")
    return dict(pairs)


def serve(path: Path, condition: str) -> None:
    doc = package(path)
    mapping(path, doc)
    history(path, doc)
    route = "/" + secrets.token_urlsafe(24) + "/"
    token = secrets.token_urlsafe(32)

    class Handler(BaseHTTPRequestHandler):
        timeout = 8

        def log_message(self, format: str, *args: object) -> None:
            pass

        def do_GET(self) -> None:
            self.respond(False)

        def do_POST(self) -> None:
            self.respond(True)

        def respond(self, post: bool) -> None:
            try:
                url = urlsplit(self.path)
                if (
                    url.path != route
                    or self.headers.get_all("Host") != [host]
                    or url.netloc
                ):
                    self.send_error(404)
                    return
                require(len(self.path) < 1024, "Request size")
                query = fields(url.query)
                d = package(path)
                require(d["pin"] == doc["pin"], "Changed manifest")
                events = history(path, d)
                data: Record = {}
                message = ""
                error = False
                if post:
                    if (
                        self.headers.get_all("Origin") != ["http://" + host]
                        or self.headers.get_content_type()
                        != "application/x-www-form-urlencoded"
                        or self.headers.get("Transfer-Encoding")
                    ):
                        self.send_error(403)
                        return
                    size = int(self.headers.get("Content-Length", "0"))
                    require(0 < size <= 65536, "Form limit")
                    data = fields(self.rfile.read(size).decode())
                    require(
                        secrets.compare_digest(data["csrf"], token), "Request token"
                    )
                    key = query["key"]
                    require(
                        data["head"] == (events[-1]["id"] if events else d["pin"]),
                        "Stale version",
                    )
                    raw = data["raw"].replace("\r\n", "\n")
                    e = preview(raw, d["items"][key]["kind"])
                    action = data["action"]
                    if action == "preview":
                        error = bool(e.error)
                        message = (
                            "Invalid preview. Check the expression below."
                            if error
                            else ("Preview validated. No decision saved.")
                        )
                    else:
                        try:
                            entry = append(
                                path,
                                data["head"],
                                key,
                                raw,
                                action,
                                data["alias"],
                                data["note"],
                                condition,
                                {k: int(data[k]) for k in METRICS},
                            )
                        except ValueError as exc:
                            error = True
                            message = "Nothing saved. " + str(exc)[:120]
                        else:
                            events.append(entry)
                            message = "Saved " + entry["status"]
                            data = {"alias": entry["alias"]}
                body = screen(
                    path, d, events, query, condition, token, data, message, error
                ).encode()
                require(len(body) <= 64_000_000, "Response limit")
            except ERRORS:
                self.send_error(400, "Invalid or stale request. Reopen the queue.")
                return
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Content-Security-Policy", "frame-ancestors 'none'")
            self.send_header("Referrer-Policy", "same-origin")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

    with HTTPServer(("127.0.0.1", 0), Handler) as server:
        host = f"127.0.0.1:{server.server_port}"
        print("http://" + host + route, flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    sub = p.add_subparsers(dest="command", required=True)
    for op in ("prepare", "serve", "validate", "export"):
        a = sub.add_parser(op, allow_abbrev=False)
        if op == "prepare":
            a.add_argument("--source", type=Path, required=True)
            a.add_argument("--evidence", type=Path, required=True)
            a.add_argument("--simulation", action="store_true")
        else:
            a.add_argument("--manifest", type=Path, required=True)
        if op in ("prepare", "export"):
            a.add_argument("--output", type=Path, required=True)
        if op == "serve":
            a.add_argument(
                "--condition", choices=("baseline", "assisted"), default="assisted"
            )
        if op == "export":
            a.add_argument(
                "--mode", choices=("draft", "reviewed", "simulation"), required=True
            )
    args = p.parse_args()
    try:
        if args.command == "prepare":
            prepare(args.source, args.evidence, args.output, args.simulation)
            path = args.output / "manifest.json"
        else:
            path = args.manifest
        if args.command == "serve":
            serve(path, args.condition)
        elif args.command == "export":
            export(path, args.mode, args.output)
        else:
            d = package(path)
            mapping(path, d)
            sys.stdout.buffer.write(encode(coverage(d, history(path, d))))
        return 0
    except ERRORS:
        print(
            "REVIEW_ERROR: check evidence, history, coverage and destination.",
            file=sys.stderr,
        )
        return 1


if __name__ == "__main__":
    sys.exit(main())
