"""Run from noema33. No weights, votes or source examples are exported."""
from collections import Counter, defaultdict
import json
from pathlib import Path
import subprocess
import sys
import tempfile

here = Path(__file__).resolve().parent


def child(folder, cycle):
    from cycles44 import run
    checkpoint = folder / "current.json"
    packet = json.loads(checkpoint.read_text())
    if packet["next"] != cycle:
        raise ValueError("unexpected checkpoint cycle")
    state = defaultdict(Counter)
    for ctx, left, right in packet["rows"]:
        if (len(ctx) != 4 or any(type(v) is not bool for v in ctx)
                or tuple(ctx) in state or type(left) is not int or type(right) is not int):
            raise ValueError("bad checkpoint")
        state[tuple(ctx)] = Counter({0: left, 1: right})
    if cycle and not state:
        raise ValueError("missing counters")
    row = run("warm", cycle, state)
    rows = [[list(ctx), v[0], v[1]] for ctx, v in sorted(state.items())]
    pending = folder / "pending.json"
    pending.write_text(json.dumps({"next": cycle + 1, "rows": rows}))
    pending.replace(checkpoint)
    print(json.dumps({k: row[k] for k in ("cycle", "hits", "by_family", "n")}))


def verify():
    rows = json.loads((here / "cycles44.json").read_text())
    expected = [r for r in rows if r["method"] == "warm"]
    if sorted(r["cycle"] for r in expected) != list(range(4)):
        raise ValueError("bad reference")
    expected.sort(key=lambda r: r["cycle"])
    with tempfile.TemporaryDirectory(dir=here) as name:
        folder = Path(name)
        checkpoint = folder / "current.json"
        checkpoint.write_text(json.dumps({"next": 0, "rows": []}))

        def step(i):
            output = subprocess.check_output(
                [sys.executable, "-B", str(here / "restart44.py"), name, str(i)],
                cwd=here.parent, timeout=20)
            result = json.loads(output)
            if result != {k: expected[i][k] for k in ("cycle", "hits", "by_family", "n")}:
                raise RuntimeError("restored scores differ")
            return result["hits"]

        hits = [step(i) for i in range(3)]
        before = checkpoint.read_bytes()
        hits.append(step(3))
        after = checkpoint.read_bytes()
        if before == after:
            raise RuntimeError("checkpoint did not advance")
        restore = folder / "restore.json"
        restore.write_bytes(before)
        restore.replace(checkpoint)
        replay = step(3)
        if checkpoint.read_bytes() != after or replay != hits[3]:
            raise RuntimeError("replayed checkpoint differs")
    print(json.dumps(dict(processes=5, warm_hits=hits, reference_by_family=True,
                          rollback_cycles=1, replay_hits=replay, counters_identical=True),
                     indent=2))


if __name__ == "__main__":
    if len(sys.argv) == 1:
        verify()
    else:
        child(Path(sys.argv[1]), int(sys.argv[2]))
