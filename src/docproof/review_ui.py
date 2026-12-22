"""Server-rendered editor. The browser never parses TeX or loads external assets."""

from html import escape
from io import BytesIO
from pathlib import Path
from urllib.parse import urlencode

from PIL import Image, ImageDraw

from .review_export import asset, image, shell, states
from .review_store import CONFIRMED, obj, preview
from .source_region import Record

# Durations are local observations. Cap idle segments instead of counting an open tab.
JS = """
const f=document.querySelector('#edit');
if(f){
 let start=performance.now(),last=start,active=0,edits=0,views=0;
 function tick(){
   const now=performance.now();
   if(!document.hidden && document.hasFocus()) active+=Math.min(now-last,30000);
   last=now;
 }
 for(const event of ['keydown','pointerdown','focus','blur','scroll'])
   window.addEventListener(event,tick,true);
 document.addEventListener('visibilitychange',tick);
 f.elements.raw.addEventListener('input',()=>edits++);
 document.querySelectorAll('details.source').forEach(d=>
   new MutationObserver(()=>{if(d.open)views++}).observe(
     d,{attributes:true,attributeFilter:['open']}));
 f.addEventListener('submit',()=>{
   tick();
   for(const [k,v] of Object.entries({active_ms:active,
     elapsed_ms:performance.now()-start,
     edits,inspections:views}))
     f.elements[k].value=Number(f.elements[k].value)+Math.round(v);
 });
}
const msg=document.getElementById('notice');
if(msg) msg.focus();
"""


def show(s: object) -> str:
    return escape(str(s))


def hidden(name: str, value: object) -> str:
    return f'<input type="hidden" name="{name}" value="{show(value)}">'


def overlay(crop: bytes, report: Record) -> str:
    edits = report["checks"]["order"]["evidence"]
    if edits.get("ambiguous"):
        return ""
    indices = [
        step["source"]
        for step in edits.get("steps", [])
        if step["source"] is not None and step["observed"] != step["predicted"]
    ]
    if not indices:
        return ""
    source = report["source"]
    x, _, _, y = source["box"]
    pad = report["receipt"]["region"]["border"]
    with Image.open(BytesIO(crop)) as im:
        picture = im.convert("RGB")
    draw = ImageDraw.Draw(picture)
    for a in source["observations"]:
        c = a["native"]
        if c["index"] in indices and c["box"]:
            left, b, right, t = c["box"]
            draw.rectangle(
                (
                    pad + 2 * (left - x),
                    pad + 2 * (y - t),
                    pad + 2 * (right - x),
                    pad + 2 * (y - b),
                ),
                outline="#b00020",
                width=1,
            )
    buf = BytesIO()
    picture.save(buf, "PNG")
    return (
        "<p>Possible disagreement at native character indices "
        + show(indices)
        + ".</p>"
        + image(buf.getvalue(), "Marked source positions " + str(indices))
    )


def hint(report: Record) -> str:
    order = report["checks"]["order"]["evidence"]
    if not order.get("ambiguous"):
        for edit in order.get("steps", []):
            if (
                edit["observed"]
                and edit["predicted"]
                and edit["observed"] != edit["predicted"]
            ):
                return (
                    f"Check character {edit['source']}. The PDF reports "
                    f"<strong>{show(edit['observed'])}</strong> and the original "
                    f"prediction has <strong>{show(edit['predicted'])}</strong>."
                )
    if any(c["status"] == "MISMATCH" for c in report["checks"].values()):
        return "Check the possible discrepancies before confirming."
    if report["source"]["boundary"]:
        return "Inspect the full page. The crop boundary is uncertain."
    return ""


def findings(report: Record, crop: bytes) -> str:
    source = report["source"]
    checks = report["checks"]
    text = [
        a["symbol"]
        for a in source["observations"]
        if a["membership"] in ("inside", "partial")
    ]
    parts = [
        '<section class="card" id="checks"><h2>Evidence to inspect</h2>',
        f"<p>Machine decision <strong>{show(report['decision'])}</strong></p>",
        "<p>Observed characters in PDF order (may be unreliable) <code>"
        + show(" ".join(text))
        + "</code></p>",
    ]
    for issue in source["boundary"] + source["issues"]:
        parts.append('<p class="notice">' + show(issue) + "</p>")
    for name, c in checks.items():
        if c["status"] == "MISMATCH":
            parts.append(f'<p class="notice">Check {name}. {show(c["reason"])}</p>')
    inventory = checks["inventory"]["evidence"]
    if inventory["missing"] or inventory["extra"]:
        parts.append(
            f"<p>Source only {show(list(inventory['missing'].items()))} · "
            f"Candidate only {show(list(inventory['extra'].items()))}</p>"
        )
    parts.append(overlay(crop, report))
    spatial = checks["spatial"]["evidence"]
    parts.append(
        f"<p>Inferred layout <strong>{show(spatial['plan']['kind'])}</strong>. "
        f"Candidate {show(spatial['comparison'].get('candidate', 'unknown'))}.</p>"
    )
    for role, value in spatial["comparison"].get("observed", {}).items():
        offered = spatial["comparison"]["proposed"].get(role, "")
        parts.append(
            f"<p>{show(role)} · observed {show(value)} · predicted {show(offered)}</p>"
        )
    parts.append("<details><summary>All checks and limitations</summary><dl>")
    for k, c in checks.items():
        parts.append(
            f"<dt>{show(k)} · {show(c['status'])}</dt><dd>{show(c['reason'])}</dd>"
        )
    parts.append(
        "</dl></details><p>Findings concern the original prediction. "
        "A discrepancy is a reason to inspect, not a confirmed error.</p></section>"
    )
    return "".join(parts)


METRICS = dict(elapsed_ms=0, active_ms=0, inspections=0, edits=0)


def screen(
    path: Path,
    d: Record,
    events: list[Record],
    query: Record,
    condition: str,
    token: str,
    form: Record | None = None,
    notice: str = "",
    error: bool = False,
) -> str:
    assisted = condition == "assisted"
    latest = states(events)
    entries = d["items"]

    def state(k: str) -> str:
        return str(latest.get(k, {}).get("status", "NOT_REVIEWED"))

    done = sum(state(k) in CONFIRMED for k in entries)
    key = query.get("key", "")
    heading = d["title"]
    h = [
        f'<div class="tag">DocProof &nbsp; / &nbsp; {condition.title()} review</div>',
        f"<h1>{show(heading)}</h1><p>{show(d['filename'])} · "
        f"{done} of {len(entries)} candidates confirmed</p>",
    ]
    if d["simulation"]:
        h.append('<p class="notice">Simulation only. No human validation.</p>')
    if notice:
        role = "alert" if error else "status"
        h.append(
            f'<p tabindex="-1" id="notice" role="{role}" class="'
            f'{"notice" if error else "good"}">{show(notice)}</p>'
        )
    if not key:
        options = {
            "page": {str(i["page"]) for i in entries.values()},
            "kind": {i["kind"] for i in entries.values()},
            "progress": {state(k) for k in entries},
        }
        if assisted:
            options.update(
                machine={i["machine"] for i in entries.values()},
                flag={f for i in entries.values() for f in i["flags"]},
            )
        h.append('<h2>Candidate queue</h2><form class="row" method="get">')
        for name, choices in options.items():
            h.append(
                f'<label>{name.title()} <select name="{name}">'
                '<option value="">All</option>'
            )
            for val in sorted(choices):
                sel = " selected" if query.get(name) == val else ""
                h.append(f"<option{sel}>{show(val)}</option>")
            h.append("</select></label>")
        h.append('<button>Filter</button><a href="?">Reset filters</a></form>')
        if assisted:
            h.append(
                "<p>Priority reflects inspection needs, not error probability.</p>"
            )
        count = 0
        for k, i in sorted(
            entries.items(), key=lambda kv: kv[1]["priority"] if assisted else 0
        ):
            if any(
                query.get(name)
                and query[name]
                not in (
                    i["flags"]
                    if name == "flag"
                    else [state(k) if name == "progress" else str(i[name])]
                )
                for name in options
            ):
                continue
            count += 1
            h.append(
                f'<section class="card"><h3><a href="?key={k}">Page {i["page"]} · '
                f"{i['kind']} · {k}</a></h3><p>{state(k)}</p>"
            )
            if assisted:
                h.append(
                    f"<p>Priority {i['priority']} · {show(i['machine'])} · "
                    f"{show(', '.join(i['flags']))}</p>"
                )
            h.append(f"<code>{show(i['raw'] or 'No prediction')}</code></section>")
        if count == 0:
            h.append("<p>No matching candidates. Reset filters to see all.</p>")
        for gap in d["gaps"]:
            h.append(f'<p class="notice">{show(gap)}</p>')
    else:
        item = entries[key]
        last = latest.get(key, {})
        values = form or {}
        raw = values.get("raw", last.get("raw", item["raw"]))
        e = preview(raw, item["kind"])
        crop = asset(path, d, key + ".png")
        report = obj(asset(path, d, key + ".json"))
        if assisted and hint(report):
            h.append(
                '<p class="notice">'
                + hint(report)
                + ' <a href="#checks">Inspect evidence</a></p>'
            )
        h.append(
            f'<nav><a href="?">All candidates</a> / Page {item["page"]} / '
            f'{key} · {item["kind"]}</nav><div class="panes"><div>'
            '<section class="card"><h2>Original source</h2>'
            '<div class="crop" style="--zoom:22rem">'
            + image(crop, "Original crop for " + key)
            + "</div>"
            f'<p class="muted">PDF bounds {show(item["box"])}</p>'
            '<details class="source"><summary>Inspect full page</summary>'
            + image(
                asset(path, d, f"page-{item['page']}.png"),
                "Original page " + str(item["page"]),
            )
            + "</details><p>Source images may require a sighted collaborator.</p>"
            f"<h3>Original prediction</h3>"
            f"<pre>{show(item['raw'] or 'No prediction')}</pre></section>"
        )
        if assisted:
            h.append(findings(report, crop))
            if last.get("recheck"):
                h.append(
                    "<aside><h2>Saved correction check</h2>"
                    + show(last["recheck"])
                    + "</aside>"
                )
        h.append(
            '</div><div><section class="card"><h2>Review transcription</h2>'
            f"<p>Saved state <strong>{state(key)}</strong></p>"
            f'<form id="edit" method="post" action="?{urlencode(dict(key=key))}">'
            + hidden("csrf", token)
            + hidden("head", events[-1]["id"] if events else d["pin"])
        )
        for name in METRICS:
            h.append(hidden(name, values.get(name, 0)))
        described = "tip problem" if e.error else "tip"
        h.append(
            '<label for="raw">Candidate LaTeX</label>'
            '<p id="tip" class="muted">Save changes before confirming.</p>'
            f'<textarea id="raw" name="raw" maxlength="4096" '
            f'aria-describedby="{described}" '
            f'aria-invalid="{str(bool(e.error)).lower()}">{show(raw)}</textarea>'
            '<button name="action" value="preview">Validate and preview</button>'
            "<h3>Candidate preview</h3>"
        )
        if e.xml:
            h.append(f'<div class="math" tabindex="0">{e.xml}</div>')
        elif e.error:
            h.append(
                f'<p class="notice" id="problem">Unable to preview at character offset '
                f"{e.error.position}. {show(e.error.message)} {show(e.error.token)}</p>"
            )
        if assisted and e.tree:
            h.append(
                "<details><summary>Notation structure</summary><pre>"
                + show(e.record()["normalized"])
                + "</pre></details>"
            )
        h.append(
            '<label for="alias">Reviewer alias (required to save)</label>'
            f'<input id="alias" name="alias" maxlength="64" '
            f'value="{show(values.get("alias", ""))}">'
            '<label for="note">Reason or question (optional)</label>'
            f'<textarea id="note" name="note" maxlength="1024">'
            f"{show(values.get('note', ''))}</textarea>"
            '<div class="row"><button name="action" value="start">Start review</button>'
            '<button name="action" value="propose">Save proposal</button>'
            '<button name="action" value="defer">Defer</button>'
            '<button name="action" value="unresolved">Mark unresolved</button></div>'
            "<p>Confirm only after comparing the saved transcription to the source.</p>"
            '<button class="primary" name="action" value="confirm">'
            "Confirm saved transcription</button>"
            '</form></section><section class="card"><h2>Review history</h2>'
        )
        for entry in events:
            if entry["key"] == key:
                h.append(
                    f"<p>{show(entry['when'])} · {show(entry['alias'])} · "
                    f"{entry['status']}</p><pre>{show(entry['raw'])}</pre>"
                    f"<p>{show(entry['note'])}</p>"
                )
        if not last:
            h.append("<p>No saved decisions.</p>")
        h.append("</section></div></div>")
    return shell(heading + " · " + (key or "Queue"), "".join(h), JS, token)
