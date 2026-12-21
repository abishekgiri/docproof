"""Deterministic evidence checks for a single supplied region."""

from collections import Counter
from dataclasses import asdict, dataclass
from statistics import median
from time import perf_counter_ns

from .math_evaluation import intersection
from .math_evidence import Evidence
from .notation import Node
from .source_region import Observation, Record, Region, require

PASS = "CHECKS_SATISFIED_WITHIN_SCOPE"
BAD = "MISMATCH_DETECTED"
REVIEW = "REVIEW_REQUIRED"
UNSUPPORTED = "UNSUPPORTED_SOURCE"
FAILED = "PROCESSING_FAILED"
OK = "SATISFIED"
DIFF = "MISMATCH"
UNKNOWN = "INCONCLUSIVE"
NA = "NOT_APPLICABLE"


@dataclass(frozen=True)
class Symbol:
    value: str
    node: str
    path: str
    span: tuple[int, int]


def project(root: Node) -> tuple[list[Symbol], list[str]]:
    out: list[Symbol] = []
    kinds: list[str] = []

    def visit(n: Node, path: str) -> None:
        kinds.append(n.kind)
        require(len(kinds) <= 256, "notation node budget")

        def emit(s: str) -> None:
            for char in s:
                out.append(Symbol(char, n.identifier, path, (n.start, n.end)))
                require(len(out) <= 128, "candidate budget")

        if n.kind == "fenced":
            emit(n.value[0])
        if not n.children:
            emit(n.value)
        for i, c in enumerate(n.children):
            visit(c, f"{path}/{n.kind}[{i}]/{c.role}")
        if n.kind == "fenced":
            emit(n.value[1])

    visit(root, "root")
    return out, kinds


def alignment(a: list[Observation], b: list[Symbol]) -> Record:
    """Unit edit DP. Saturate path count at two and keep one witness."""
    n, m = len(a), len(b)
    require(max(n, m) <= 128, "alignment budget")
    cost = [[0] * (m + 1) for _ in range(n + 1)]
    paths = [[1] * (m + 1) for _ in range(n + 1)]
    back: dict[tuple[int, int], tuple[int, int]] = {}
    for i in range(n + 1):
        for j in range(m + 1):
            if not i + j:
                continue
            options = []
            if i and j:
                options.append(
                    (
                        cost[i - 1][j - 1] + (a[i - 1].symbol != b[j - 1].value),
                        i - 1,
                        j - 1,
                    )
                )
            if i:
                options.append((cost[i - 1][j] + 1, i - 1, j))
            if j:
                options.append((cost[i][j - 1] + 1, i, j - 1))
            best = min(v for v, _, _ in options)
            winners = [(p, q) for v, p, q in options if v == best]
            cost[i][j] = best
            paths[i][j] = min(2, sum(paths[p][q] for p, q in winners))
            back[i, j] = winners[0]
    steps = []
    i, j = n, m
    while i + j:
        p, q = back[i, j]
        left = a[i - 1] if p < i else None
        right = b[j - 1] if q < j else None
        steps.append(
            dict(
                source=left.native.index if left else None,
                candidate=right.node if right else None,
                span=right.span if right else None,
                observed=left.symbol if left else None,
                predicted=right.value if right else None,
            )
        )
        i, j = p, q
    return dict(distance=cost[n][m], ambiguous=paths[n][m] > 1, steps=steps[::-1])


def x(o: Observation) -> float:
    return (o.native.origin or (0.0, 0.0))[0]


def y(o: Observation) -> float:
    return (o.native.origin or (0.0, 0.0))[1]


def layout(region: Region, items: list[Observation]) -> Record:
    """Propose spatial roles using PDF coordinates only."""
    if not items:
        return dict(kind="missing", groups={})
    em = max(o.native.size or 1.0 for o in items)
    main = [o for o in items if (o.native.size or 1) >= 0.86 * em]
    base = median(y(o) for o in main)
    marks = [m for m in region.objects if m.box and intersection(m.box, region.box)]
    bars = [
        m
        for m in marks
        if m.box
        and m.kind == "path"
        and m.box[2] - m.box[0] >= 0.5 * em
        and m.box[3] - m.box[1] <= 0.18 * em
    ]
    rows: list[list[Observation]] = []
    for o in sorted(items, key=y, reverse=True):
        if not rows or abs(y(o) - y(rows[-1][0])) > 0.14 * em:
            rows.append([])
        rows[-1].append(o)
    groups: dict[str, list[Observation]] = {}
    kind = "complex"

    def linear(row: list[Observation]) -> bool:
        return (
            bool(row)
            and max(map(y, row)) - min(map(y, row)) <= 0.10 * em
            and all(
                0.08 * em < x(b) - x(a) < 1.7 * em
                for a, b in zip(row, row[1:], strict=False)
            )
        )

    if len(marks) == 1 and len(bars) == 1 and bars[0].box:
        left, low, r, high = bars[0].box
        mid = (low + high) / 2
        above = [a for a in items if a.native.box and a.native.box[1] >= mid - 0.5]
        below = [a for a in items if a.native.box and a.native.box[3] <= mid + 0.5]
        if (
            len(above) + len(below) == len(items)
            and linear(above)
            and linear(below)
            and all(
                a.native.box
                and left - 1 <= a.native.box[0]
                and a.native.box[2] <= r + 1
                for a in items
            )
        ):
            kind = "fraction"
            groups = dict(numerator=above, denominator=below)
        elif any(o.symbol == "√" for o in items):
            kind = "radical"
            groups = dict(
                radicand=[o for o in items if left - 1 <= x(o) < r and y(o) < mid]
            )
    if not marks:
        if linear(items) and len(main) == len(items):
            kind = "line"
            groups = dict(baseline=items)
        elif (
            len(items) == 2
            and len(main) == 1
            and main[0] == items[0]
            and (
                0.16 * em <= abs(y(items[1]) - base) <= 0.95 * em
                and 0.12 * em < x(items[1]) - x(items[0]) < 1.45 * em
            )
        ):
            kind = "script"
            groups = {
                "base": main,
                "superscript" if y(items[1]) > base else "subscript": [items[1]],
            }
        elif any(o.symbol in ("∑", "∫", "∏") for o in items):
            op = next(o for o in items if o.symbol in ("∑", "∫", "∏"))
            limits = [
                o
                for o in items
                if abs(x(o) - x(op)) < 1.6 * em and (o.native.size or em) < 0.9 * em
            ]
            kind = "limits"
            groups = dict(
                superscript=[o for o in limits if y(o) > y(op) + 0.15 * em],
                subscript=[o for o in limits if y(o) < y(op) - 0.1 * em],
            )
        elif len(rows) > 1 and all(linear(z) for z in rows):
            kind = "rows"
            groups = {f"row[{i}]": row for i, row in enumerate(rows)}
    return dict(
        kind=kind,
        em=em,
        rows=[[o.native.index for o in row] for row in rows],
        groups={k: [o.native.index for o in v] for k, v in groups.items()},
        values={k: "".join(o.symbol for o in v) for k, v in groups.items()},
        bars=[m.index for m in bars],
    )


def relation(
    plan: Record, symbols: list[Symbol], kinds: list[str]
) -> tuple[str, Record]:
    kind = plan["kind"]
    expected = (
        "frac"
        if "frac" in kinds
        else "scripts"
        if "scripts" in kinds
        else "sqrt"
        if "sqrt" in kinds
        else "table"
        if "table" in kinds
        else "line"
    )
    data: Record = dict(candidate=expected)
    if kind == "line":
        return (OK if expected == "line" else UNKNOWN), data
    if kind in ("complex", "missing"):
        return UNKNOWN, data
    if kind == "rows":
        data["candidate_rows"] = kinds.count("row")
        return (
            DIFF
            if "table" in kinds and len(plan["rows"]) != kinds.count("row")
            else UNKNOWN
        ), data
    values = plan["values"]
    proposed = {
        k: "".join(s.value for s in symbols if k in s.path.split("/")) for k in values
    }
    data.update(observed=values, proposed=proposed)
    if kind in ("radical", "limits"):
        return (DIFF if all(values.values()) and proposed != values else UNKNOWN), data
    if kind == "script" and expected != "scripts":
        return DIFF, data
    if kind == "fraction" and expected != "frac":
        return DIFF, data
    if kinds.count("frac") + kinds.count("scripts") != 1:
        return UNKNOWN, data
    if sum(map(len, proposed.values())) != len(symbols):
        return DIFF, data
    return (OK if proposed == values else DIFF), data


def evaluate(region: Region, e: Evidence, times: dict[str, int]) -> Record:
    checks: Record = {}
    start = perf_counter_ns()

    def check(key: str, status: str, why: str, **details: object) -> None:
        nonlocal start
        checks[key] = dict(version=1, status=status, reason=why, evidence=details)
        now = perf_counter_ns()
        times[key] = now - start
        start = now

    check(
        "syntax",
        OK if e.validation else "UNSUPPORTED",
        e.status,
        issue=asdict(e.error) if e.error else None,
    )
    items = sorted(
        [o for o in region.observations if o.membership in ("inside", "partial")], key=x
    )
    require(len(items) <= 128, "source symbol budget")
    symbols, kinds = project(e.tree) if e.tree and e.validation else ([], [])
    ids = [o.native.index for o in items]
    check(
        "quality",
        UNKNOWN if region.issues or not items else OK,
        "Inspect mapping, visibility and membership",
        issues=region.issues,
        indices=ids,
    )
    check(
        "completeness",
        UNKNOWN if region.boundary else OK,
        "Local guard only, omitted regions can escape",
        issues=region.boundary,
    )
    usable = bool(items and symbols)
    observed = Counter(o.symbol for o in items)
    predicted = Counter(s.value for s in symbols)
    inventory = NA if not usable else OK if observed == predicted else DIFF
    check(
        "inventory",
        inventory,
        "Compare visible symbol multiplicity",
        missing=observed - predicted,
        extra=predicted - observed,
        indices=ids,
        nodes=[s.node for s in symbols],
    )
    plan = layout(region, items)
    spatial, details = relation(plan, symbols, kinds) if usable else (NA, {})
    check(
        "spatial",
        spatial,
        "Compare hypothesized roles with notation paths",
        plan=plan,
        comparison=details,
    )
    order = NA
    edits: Record = {}
    if plan["kind"] == "line" and usable:
        edits = alignment(items, symbols)
        order = UNKNOWN if edits["ambiguous"] else DIFF if edits["distance"] else OK
    check("order", order, "Increasing origin x on a single baseline", **edits)
    restricted = any(
        k in kinds
        for k in (
            "text",
            "textrm",
            "mathrm",
            "overline",
            "table",
            "sqrt",
            "large",
            "prime",
            "function",
            "operatorname",
        )
    )
    check(
        "scope",
        OK
        if not restricted and plan["kind"] in ("line", "fraction", "script")
        else "UNSUPPORTED",
        "Linear runs, one terminal script or one simple fraction",
    )
    if not e.validation or not items or region.page.rotation_clockwise:
        b = c = d = primary = UNSUPPORTED
    else:
        b = BAD if inventory == DIFF else PASS
        c = BAD if order == DIFF else PASS if order == OK else REVIEW
        if DIFF in (inventory, order, spatial):
            d = BAD
        elif spatial == OK and (plan["kind"] != "line" or order == OK):
            d = PASS
        else:
            d = REVIEW
        if region.issues or region.boundary:
            primary = REVIEW
        elif restricted or plan["kind"] not in ("line", "fraction", "script"):
            primary = (
                BAD
                if spatial == DIFF and plan["kind"] in ("rows", "limits", "radical")
                else UNSUPPORTED
            )
        else:
            primary = d
    if primary == PASS:
        require(
            all(
                v["status"] == OK
                or (
                    k == "order"
                    and v["status"] == NA
                    and plan["kind"] in ("fraction", "script")
                )
                for k, v in checks.items()
            ),
            "mandatory check unresolved",
        )
    if not e.raw:
        primary = REVIEW
    strict = (
        primary
        if primary != PASS or (plan["kind"] == "line" and len(observed) == len(items))
        else REVIEW
    )
    methods = dict(
        A=PASS if e.validation else UNSUPPORTED,
        B=b,
        C=c,
        D=d,
        E=primary,
        strict=strict,
        all_review=REVIEW,
    )
    times["decision"] = perf_counter_ns() - start
    return dict(
        methods=methods,
        decision=primary,
        checks=checks,
        source=asdict(region),
        symbols=[asdict(s) for s in symbols],
        candidate_status=e.status,
        limitations=e.uncertainty(),
        action="Inspect region, character indices and notation roles",
        unresolved=[k for k, v in checks.items() if v["status"] not in (NA, OK)],
    )
