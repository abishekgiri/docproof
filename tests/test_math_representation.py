import json
import subprocess
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

import pytest

from docproof.math_evidence import compare, convert, encode, parse, recognition
from docproof.mathml import NS, validate
from docproof.notation import Failure, Limits, tokenize
from scripts.evaluate_math_representation import signature

doc = Path("docs/research")
cases = json.loads((doc / "math-representation-manifest.json").read_bytes())


def test_lexer_preserves_offsets_and_raw_text() -> None:
    raw = "π + \\alpha_2\\,\\text{a  b, c}\r\n"
    tokens = tokenize(raw)
    assert "".join(t.raw for t in tokens) == raw
    assert all(raw[t.start : t.end] == t.raw for t in tokens)
    assert tokens[4].value == "α" and tokens[4].start == 4
    e = convert(parse(raw))
    assert e.xml and "<mtext>a  b, c</mtext>" in e.xml
    assert e.raw == raw
    assert encode(e.record()) == encode(convert(parse(raw)).record())


def test_fraction_spans_and_nested_roles() -> None:
    raw = r"\frac{x_i^2}{\frac a b}"
    e = parse(raw)
    assert e.tree
    top = e.tree.children[0]
    num, den = top.children
    assert (num.role, den.role) == ("numerator", "denominator")
    assert raw[den.start : den.end] == r"{\frac a b}"
    assert den.children[0].children[0].kind == "frac"
    base, sub, sup = num.children[0].children[0].children
    assert (base.role, sub.role, sup.role) == ("base", "subscript", "superscript")
    assert (base.value, sub.value, sup.value) == ("x", "i", "2")


def test_explicit_ambiguity_and_no_algebra() -> None:
    e = parse("|A|f(x)")
    assert "Bar meaning unspecified" in e.uncertainty()
    assert "Juxtaposition unspecified" in e.uncertainty()
    for a, b in [
        ("x+x", "2x"),
        ("x^12", "x^{12}"),
        ("x_i^2", "x_{i^2}"),
        ("1.0", "1"),
        ("xy", "yx"),
        ("x/{a+b}", "x/a+b"),
    ]:
        assert compare(parse(a), parse(b))["differences"]


def test_expected_layout() -> None:
    for raw, expected in cases["expected"].items():
        e = convert(parse(raw))
        assert e.xml and e.validation
        root = ET.fromstring(e.xml)
        assert root.tag == "{" + NS + "}math"
        assert signature(root[0]) == expected


def test_limits_and_delimiters() -> None:
    e = convert(parse(r"\sum_i^2+\prod_k+\sum^n+\int_0^1", block=True))
    assert e.xml and 'display="block"' in e.xml
    assert all(
        f"<{tag}>" in e.xml for tag in ("munderover", "munder", "mover", "msubsup")
    )
    m = convert(parse(r"\begin{pmatrix}x&y\\z&1\end{pmatrix}"))
    assert m.xml and m.xml.count("<mtd>") == 4 and "<mo>(</mo>" in m.xml


def test_complete_consumption_and_errors() -> None:
    for s in (
        "",
        "x+",
        "a}",
        "x^2^3",
        "a__1",
        "x'^{2}",
        "[x)",
        "x\\right)",
        "1.",
        r"\begin{array}x\end{array}",
        r"\begin{matrix}a&\end{matrix}",
        r"\begin{matrix}\begin{matrix}x\end{matrix}\end{matrix}",
        r"\sqrt[]x",
        r"\frac{a}{}",
        r"x\bad{y}",
        r"\mathrm{xyz}",
    ):
        e = convert(parse(s))
        assert e.error and e.tree is None and e.xml is None, s
        assert 0 <= e.error.position <= len(s)
    for _, a, b in cases["reject"]:
        assert parse(a).tree and parse(b).error
        assert compare(parse(a), parse(b))["status"] == "NOT_COMPARABLE"


def test_hostile_data() -> None:
    for s in cases["unsafe"] + [
        "\ud800",
        "x\x00",
        "x\u202e",
        r"\text{\input{x}}",
        r"\operatorname{foo}",
        r"\def\x{y}",
        r"x\write18{dummy}",
    ]:
        e = convert(parse(s))
        assert e.error and not e.xml
        assert json.loads(encode(e.record()))["raw"] == s


def test_resource_limits() -> None:
    for raw in (
        "x" * 4097,
        "a" * 1025,
        "{" * 25 + "x" + "}" * 25,
        r"\begin{matrix}" + "&".join(["a"] * 13) + r"\end{matrix}",
        r"\begin{matrix}" + r"\\".join(["a"] * 13) + r"\end{matrix}",
    ):
        assert parse(raw).status == "RESOURCE_LIMIT_EXCEEDED"
    assert parse("xx", limits=Limits(tokens=1)).error
    assert parse("xx", limits=Limits(length=1)).error
    with pytest.raises(ValueError):
        Limits(depth=500)
    for limits in (Limits(output=16), Limits(elements=2), Limits(xml_depth=3)):
        failed = convert(parse(r"\sqrt{x}"), limits)
        assert (
            failed.tree
            and failed.status == "OUTPUT_VALIDATION_FAILED"
            and not failed.xml
        )


def test_reject_modified_output() -> None:
    e = convert(parse(r"\frac a b"))
    assert e.tree and e.xml
    xml = e.xml
    for changed in [
        xml.replace(NS, "urn:other"),
        xml.replace("mfrac", "script"),
        xml.replace("mrow", "annotation"),
        xml.replace("<mi>", '<mi onclick="x">'),
        xml.replace("<mi>", '<mi href="https://example.invalid">'),
        xml.replace("<mi>a</mi>", ""),
        xml.replace(">a<", ">c<"),
        xml.replace(">a<", ">b<").replace(">b</mi></mfrac>", ">a</mi></mfrac>"),
        '<!DOCTYPE math [<!ENTITY x "a">]>' + xml,
        xml + "<!--extra-->",
        xml[:-2],
    ]:
        with pytest.raises(Failure):
            validate(changed, e.tree)


def test_controlled_pairs() -> None:
    for _, a, b in cases["mutations"]:
        assert compare(parse(a), parse(b))["status"] == "DIFFERENT_SUPPORTED_STRUCTURE"
    disagreements = set()
    for label, a, b in cases["controls"]:
        status = compare(parse(a), parse(b))["status"]
        assert status != "NOT_COMPARABLE"
        if status != "IDENTICAL_SUPPORTED_STRUCTURE":
            disagreements.add(label)
    assert disagreements <= {"function", "brackets"}


def test_observed_differences_and_crop_provenance() -> None:
    pilot = json.loads((doc / "phase2b-results.json").read_bytes())
    rows = {row["id"]: row for row in pilot["rows"] if row["condition"] == "B"}
    for key, expected in [
        ("register-1", "operator"),
        ("quadrature-7", "subscript"),
        ("switching-3", "row[2]"),
    ]:
        row = rows[key]
        e = convert(recognition(dict(row, model=pilot["model"])))
        assert e.raw == row["raw"] and e.provenance["source"] == row["source"]
        assert e.provenance["model"]["revision"] == pilot["model"]["revision"]
        assert "reference" not in e.provenance
        delta = compare(parse(row["reference"]), e)
        assert expected in str(delta["differences"])
    assert "AMBIGUOUS_BOUNDARY" in recognition(rows["switching-3"]).uncertainty()
    assert recognition(rows["lab-4"]).status == "UNSUPPORTED_COMMAND"


def test_python_cli(tmp_path: Path) -> None:
    def invoke(module: str, *args: str | Path) -> subprocess.CompletedProcess[bytes]:
        return subprocess.run(
            [sys.executable, "-m", "docproof.math_" + module, *args],
            capture_output=True,
            check=False,
        )

    tex = tmp_path / "example.tex"
    tex.write_bytes(b"x^2\r\n")
    out = tmp_path / "x.json"
    xml = tmp_path / "x.mml"
    assert (
        invoke(
            "convert", "--input", tex, "--output", out, "--mathml-output", xml
        ).returncode
        == 0
    )
    record = json.loads(out.read_bytes())
    assert record["raw"] == "x^2\r\n" and record["mathml"] == xml.read_text()
    assert invoke("convert", "--latex", "y", "--output", out).returncode == 2
    assert json.loads(out.read_bytes()) == record
    assert invoke("convert", "--latex", "x^").returncode == 1
    assert invoke("compare", "--reference", tex, "--candidate", tex).returncode == 0
    source = tmp_path / "pred.json"
    source.write_bytes(
        encode({"raw": "π", "status": "RECOGNIZED_UNVERIFIED", "input_sha256": "abc"})
    )
    assert (
        json.loads(invoke("convert", "--recognition", source).stdout)["provenance"][
            "input_sha256"
        ]
        == "abc"
    )
    source.write_bytes(b"[" * 5000 + b"]" * 5000)
    assert invoke("convert", "--recognition", source).returncode == 2
    tex.write_bytes(b"\xff")
    assert invoke("convert", "--input", tex).returncode == 2
