"""Static, self-contained HTML. Only regenerated native math enters markup."""

from base64 import b64encode
from html import escape
from pathlib import Path

from .cli import publish
from .math_evaluation import intersection
from .review_store import CONFIRMED, history, obj, package, preview, read
from .source_region import Record, digest, require

STYLE = """
*{box-sizing:border-box}body{margin:0;background:#f5f6f3;color:#152e32;
font:1rem/1.55 system-ui,sans-serif;overflow-wrap:anywhere}
main,header,footer{max-width:75rem;padding:1rem clamp(.8rem,4vw,3rem);margin:auto}
article,section.card,aside{background:white;border:1px solid #bdcbc7;
border-radius:.65rem;padding:clamp(.8rem,2vw,1.5rem);margin-block:1rem}
h1,h2,h3{line-height:1.2;margin:.4em 0}h1{font-size:clamp(1.75rem,4vw,2.55rem)}
a{color:#075b61;text-underline-offset:.2em}summary{cursor:pointer;color:#074e54}
small,.muted{color:#425b60;font-size:.93rem}
.notice{padding:.85rem;background:#fff0cd;color:#593900;border-left:.3rem solid #9a5000}
.good{padding:.85rem;background:#d8f3ea;color:#12483b}
:focus-visible{outline:3px solid #8e36ab;outline-offset:4px}
img{max-width:100%;height:auto}pre,code{white-space:pre-wrap;overflow-wrap:anywhere}
article{max-width:55rem;margin:1rem auto;font:1.15rem/1.7 Georgia,serif}
.math{overflow:auto;padding:1rem .4rem;font-size:1.35em}
button,input,select,textarea{font:inherit;max-width:100%;border:1px solid #637a7b;
background:white;color:inherit;border-radius:.35rem;padding:.58rem .8rem}
button{font-weight:600;cursor:pointer}button:hover{background:#edf1ef}
button.primary{background:#075b55;color:white}button.primary:hover{background:#06423d}
label{display:block;font-weight:600;margin-top:.65rem}
textarea{width:100%;font-family:monospace;min-height:5rem}
.row{display:flex;gap:.7rem;align-items:center;flex-wrap:wrap;margin:.65rem 0}
.panes{display:grid;gap:1rem;grid-template-columns:repeat(2,minmax(0,1fr))}
.panes>*{min-width:0}.tag{color:#174a50;font-size:.85rem;font-weight:650;
letter-spacing:.04em}.crop{padding:1rem;border:1px dashed #8ea39d;text-align:center}
.crop img{width:var(--zoom,auto);image-rendering:auto}
.skip{position:absolute;left:-10000px}.skip:focus{position:static}
@media(max-width:52rem){.panes{display:block}.row>*{max-width:100%}}
"""


def shell(title: str, body: str, script: str = "", nonce: str = "") -> str:
    policy = "default-src 'none'; img-src data:; "
    policy += "style-src 'unsafe-inline'; base-uri 'none'; "
    policy += (
        f"script-src 'nonce-{nonce}'; form-action 'self'"
        if script
        else "form-action 'none'"
    )
    js = f'<script nonce="{nonce}">{script}</script>' if script else ""
    return (
        '<!doctype html><html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        f'<meta http-equiv="Content-Security-Policy" content="{policy}">'
        f"<title>{escape(title)} · DocProof</title><style>{STYLE}</style></head>"
        '<body><a class="skip" href="#main">Skip to content</a>'
        f'<main id="main">{body}</main>{js}</body></html>'
    )


def image(data: bytes, alt: str) -> str:
    require(data.startswith(b"\x89PNG\r\n\x1a\n"), "PNG expected")
    encoded = b64encode(data).decode()
    return f'<img alt="{escape(alt)}" src="data:image/png;base64,{encoded}">'


def asset(path: Path, d: Record, name: str) -> bytes:
    content = read(path.parent / name, 48_000_000)
    require(digest(content) == d["assets"][name], "Stale asset")
    return content


def states(events: list[Record]) -> Record:
    return {e["key"]: e for e in events}


def mapping(path: Path, d: Record) -> None:
    """Require complete supplied flow in page order and exact outside glyph sequence."""
    if not d["flow"]:
        require(bool(d["gaps"]), "Missing coverage")
        return
    require(len(d["flow"]) == len(d["pages"]), "Incomplete reading map")
    seen = []
    for n, rows in enumerate(d["flow"], 1):
        p = obj(asset(path, d, f"text-{n}.json"))["pages"][0]
        items = {k: v for k, v in d["items"].items() if v["page"] == n}
        sequence: list[str] = []
        for c in p["characters"]:
            if (c["char"] or "").isspace():
                continue
            require(bool(c["box"] and c["char"]), "Unmapped character")
            hits = [k for k, v in items.items() if intersection(v["box"], c["box"])]
            if hits:
                require(len(hits) == 1, "Overlapping assignments")
                token = "{" + hits[0] + "}"
                if not sequence or sequence[-1] != token:
                    sequence.append(token)
            else:
                sequence.append(c["char"])
        mapped = ""
        for role, left, key, right in rows:
            require(role in ("heading", "paragraph", "equation"), "Invalid block")
            if key:
                require(
                    key in items
                    and (items[key]["kind"] == "display") == (role == "equation"),
                    "Wrong association",
                )
                seen.append(key)
            mapped += left + ("{" + key + "}" if key else "") + right
        require(
            "".join(mapped.split()) == "".join(sequence), "Reading map disagreement"
        )
    require(sorted(seen) == sorted(d["items"]), "Duplicate or missing candidate")


def coverage(d: Record, events: list[Record]) -> Record:
    latest = states(events)
    items = d["items"]
    done = [k for k, e in latest.items() if e["status"] in CONFIRMED]
    pages = len(d["pages"])
    partial = bool(d["gaps"])
    unsupported = (
        sum(not p["content"]["usable_nonspace"] for p in d["pages"]) if partial else 0
    )
    return dict(
        source_pages=pages,
        processed=0 if partial else pages,
        partial=pages - unsupported if partial else 0,
        unsupported_pages=unsupported,
        detected_candidates=len(items),
        recognition_records=sum(
            bool(i["raw"]) and i["provider"] != "manual" for i in items.values()
        ),
        supplied_manual=sum(i["provider"] == "manual" for i in items.values()),
        confirmed=len(done),
        reviewed=len(latest),
        awaiting=[k for k in items if k not in done],
        unsupported=[k for k, i in items.items() if "unsupported" in i["flags"]],
        unresolved_regions=d["gaps"],
        reading_order="uncertain" if partial else "supplied map",
        tables_and_figures="unassessed, inspect source" if partial else "none declared",
        warnings=[p["warnings"] for p in d["pages"]],
        simulation=d["simulation"],
    )


def export(path: Path, mode: str, out: Path) -> None:
    d = package(path)
    mapping(path, d)
    events = history(path, d)
    report = coverage(d, events)
    current = states(events)
    require(mode in ("draft", "reviewed", "simulation"), "Unknown mode")
    if mode != "draft":
        require(not d["gaps"] and not report["awaiting"], "Unresolved work")
        require((mode == "simulation") == d["simulation"], "Simulation boundary")
    title = {
        "draft": "Research draft",
        "reviewed": "Human-reviewed transcription",
        "simulation": "Simulated review demonstration",
    }[mode]
    if d["gaps"]:
        title = "Partial " + title.lower()
    if d["simulation"] and mode == "draft":
        title += " · simulated records"
    h = [f'<p class="tag">{title}</p><h1>{escape(d["title"])}</h1>']
    if mode == "draft":
        h.append(
            '<p class="notice">Unreviewed or potentially incomplete material. '
            "Check the source before use.</p>"
        )
    if d["simulation"]:
        h.append('<p class="notice">Simulation only. No human validation.</p>')
    h.append(
        "<p>Coverage applies to detected candidates only. "
        "No assurance of full detection or accessibility conformance.</p>"
    )
    h.append("<details><summary>Coverage and provenance</summary><dl>")
    for k, v in report.items():
        h.append(f"<dt>{k.replace('_', ' ')}</dt><dd>{escape(str(v))}</dd>")
    h.append(
        f"</dl>Source {escape(d['filename'])} · {escape(d['document'])}"
        f"<br>Review version {events[-1]['id'] if events else d['pin']}</details>"
    )
    for gap in d["gaps"]:
        h.append(f'<p class="notice">Unresolved — {escape(gap)}</p>')

    def expression(key: str) -> str:
        item = d["items"][key]
        last = current.get(key, {})
        state = last.get("status", "NOT_REVIEWED")
        math = preview(last.get("raw", item["raw"]), item["kind"])
        confirmed = state in CONFIRMED
        if mode != "draft":
            require(confirmed and bool(math.validation), "Invalid math")
        label = "" if confirmed else f"<strong> [Unverified · {state}] </strong>"
        ref = f' <a href="#ref-{key}">Source {key}</a>'
        xml = math.xml or "[Unsupported or missing expression]"
        if item["kind"] == "display":
            xml = f'<div class="math">{xml}</div>'
        return label + xml + ref

    for n in range(1, len(d["pages"]) + 1):
        h.append(
            f'<article><h2>Page {n}</h2><a href="#page-{n}">View original page {n}</a>'
        )
        items = {k: v for k, v in d["items"].items() if v["page"] == n}
        if d["flow"]:
            for role, left, key, right in d["flow"][n - 1]:
                tag = {"heading": "h3", "paragraph": "p", "equation": "div"}[role]
                h.append(
                    f"<{tag}>"
                    + escape(left)
                    + (expression(key) if key else "")
                    + escape(right)
                    + f"</{tag}>"
                )
        else:
            p = obj(asset(path, d, f"text-{n}.json"))["pages"][0]
            h.append("<h3>Extracted lines in provisional order</h3>")
            for line in p["lines"]:
                if any(intersection(i["box"], line["box"]) for i in items.values()):
                    fragments: list[str] = []
                    for ix in line["indices"]:
                        char = p["characters"][ix]
                        box = char["box"]
                        if box and any(
                            intersection(i["box"], box) for i in items.values()
                        ):
                            if not fragments or fragments[-1] != " […] ":
                                fragments.append(" […] ")
                        elif char["char"]:
                            fragments.append(char["char"])
                    h.append("<p>" + escape("".join(fragments)) + "</p>")
                    h.append(
                        f"<p>Mixed line {escape(line['id'])} unresolved. "
                        f'<a href="#page-{n}">Inspect line on page {n}</a>.</p>'
                        "<details><summary>Original line evidence including possible "
                        "prose inside the crop</summary><pre>"
                        + escape(line["text"])
                        + "</pre></details>"
                    )
                else:
                    h.append("<p>" + escape(line["text"]) + "</p>")
            h.append("<h3>Candidate appendix · placement unresolved</h3>")
            h.extend("<div>" + expression(k) + "</div>" for k in items)
        h.append("</article>")
        h.append(f'<section id="page-{n}"><h2>Source page {n}</h2>')
        h.append(
            image(
                asset(path, d, f"page-{n}.png"),
                f"Original page {n}. Visual inspection may require assistance.",
            )
        )
        for key, item in items.items():
            h.append(
                f'<h3 id="ref-{key}">Region {key}</h3><p>Original machine assessment '
                f"{escape(item['machine'])} · {escape(', '.join(item['flags']))} · "
                f"PDF bounds {escape(str(item['box']))}</p>"
            )
            h.append(image(asset(path, d, key + ".png"), "Original region " + key))
        h.append("</section>")
    payload = shell(title + " · " + d["title"], "".join(h)).encode()
    require(len(payload) <= 64_000_000, "HTML limit")
    publish(out, payload)
