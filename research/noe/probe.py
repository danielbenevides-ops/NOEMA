"""Probe the original .noe interpreter and IR generator without running their demos."""
import json
from pathlib import Path

from language.noema_lang import Mind


def load_compiler():
    path = Path(__file__).resolve().parents[2] / "language" / "compiler.py"
    prefix, marker, _ = path.read_text(encoding="utf-8").partition("\nn=1000\n")
    if not marker:
        raise RuntimeError("compiler benchmark boundary missing")
    namespace = {"__file__": str(path), "__name__": "noe_probe_compiler"}
    exec(compile(prefix, str(path), "exec"), namespace)
    return namespace["compile_noe"]


def cases():
    for op in "+ - * / // % ** == != < <= > >= and or & | ^ << >>".split():
        yield "op:" + op, f"sense x = 3\nderive y = x {op} 2"
    for expr in ("-1", "+1", "0-1", "not 1", "~1", "(1+2)*3", "True", "2.5",
                 "'a'", "[1]", "(1,2)", "{1}", "{1:2}", "[1][0]", "1 if 1 else 0",
                 "abs(1)", "(lambda x: 1)(2)", "9223372036854775808"):
        yield "expr:" + expr, "derive y = " + expr
    for name in ("a_1", "ação", "two words", "1x", "if", "x.y", ""):
        yield "declare:" + name, f"sense {name} = 2"
        yield "read:" + name, f"sense {name} = 2\nderive y = {name}"
    yield from {
        "sense_negative": "sense x = -1",
        "sense_expression": "sense x = 1+1",
        "sense_reference": "sense x = 1\nsense y = x",
        "duplicate": "sense x = 1\nderive x = 2",
        "missing": "derive y = x",
        "forward": "derive y = x\nsense x = 1",
        "self": "derive x = x+1",
        "cycle": "derive x = y\nderive y = x",
        "repeat": "sense x = 2\nderive y = x+x",
        "if": "if x = 1",
        "while": "while x = 1",
        "for": "for x = 1",
        "function": "def f = 1",
        "known_call": "sense f = 1\nderive y = f(2)",
        "known_attribute": "sense x = 1\nderive y = x.a",
        "update_statement": "sense x = 1\nupdate x = 2",
        "comment": "# comment\nsense x = 1",
        "inline_comment": "sense x = 1 # comment",
        "empty": "",
        "diamond": ("sense x = 2\nsense z = 9\nderive a = x+x\nderive b = x*3\n"
                    "derive c = a+b\nderive d = z+1"),
    }.items()


def probe(name, source, compiler):
    result = {"name": name, "source": source}
    stage = "parse"
    try:
        m = Mind(source)
        stage = "get"
        result["values"] = {k: m.get(k) for k in m.nodes}
        if name == "diamond":
            stage = "update"
            m.count = 0
            m.sense("x", 2)
            assert not m.dirty
            m.sense("x", 4)
            assert m.dirty == {"a", "b", "c"} and m.count == 0
            assert m.get("c") == 20 and m.get("c") == 20 and m.count == 3
            result["reevaluations"] = m.count
        result["mind"] = "ok"
    except (ValueError, KeyError, SyntaxError) as exc:
        result["mind"] = f"{stage}:{type(exc).__name__}:{exc}"
    try:
        _, ir = compiler(source)
    except (ValueError, KeyError, SyntaxError, AssertionError) as exc:
        result["compiler"] = type(exc).__name__
    else:
        result["compiler"] = "ok"
        result["deps"] = [row[2] for row in ir]
        if name == "diamond":
            assert result["deps"] == [[], [], [0], [0], [2, 3], [1]]
    return result


def main():
    if not __debug__:
        raise RuntimeError("assertions must be enabled")
    compiler = load_compiler()
    rows = [probe(name, src, compiler) for name, src in cases()]
    print(json.dumps({
        "scope": "Mind construction and all reads; compile_noe IR only, no native execution",
        "total": len(rows),
        "accepted": {k: sum(r[k] == "ok" for r in rows) for k in ("mind", "compiler")},
        "disagreements": [r["name"] for r in rows if
                          (r["mind"] == "ok") != (r["compiler"] == "ok")],
        "cases": rows,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
