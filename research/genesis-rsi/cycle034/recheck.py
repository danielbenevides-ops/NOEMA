"""Repeat cycle 033 with unsigned target arithmetic and a larger holdout."""
from pathlib import Path
import json
import subprocess


def stats(rows):
    return sum(r["success"] for r in rows), sum(r["work"] for r in rows)

def freeze():
    records = list(map(json.loads, Path("cycle032/selector.jsonl").read_text().splitlines()))
    assert [r["task"] for r in records] == list(range(14))
    policy = {}
    for r in records:
        for key in ("baseline", "selected"):
            assert [x["seed"] for x in r[key]] == list(range(35001, 35065))
        b, w = stats(r["baseline"])
        s, v = stats(r["selected"])
        if s >= b and 10*v <= 9*w:
            policy[str(r["task"])] = r["chosen"]
    return policy

def run(task, op, seeds, binary):
    seeds = list(seeds)
    raw = subprocess.check_output(["taskset", "-c", "0", binary,
        "16", "3", "24", str(task), op, *map(str, seeds)], text=True, timeout=900)
    rows = [line.split() for line in raw.splitlines()]
    assert [int(x[0]) for x in rows] == seeds
    assert all(x[-1].startswith("W=") for x in rows)
    return [dict(seed=int(x[0]), success=x[4]=="65536", work=int(x[-1][2:])) for x in rows]



out = Path("cycle034")
out.mkdir(exist_ok=True)
src = Path("cycle028/trial.cpp").read_text()
before = "int target(int x,int y) {"
assert src.count(before) == 1
src = src.replace(before, "int target(unsigned x,unsigned y) {")
(out/"trial.cpp").write_text(src)
subprocess.run(["g++", "-O3", "-std=c++17", str(out/"trial.cpp"), "-o", str(out/"trial")], check=True)
policy = json.loads(Path("cycle033/policy.json").read_text())
assert policy == freeze()
path = out/"fresh.jsonl"
done = {}
if path.exists():
    for line in path.read_text().splitlines():
        r = json.loads(line)
        key = str(r["task"])
        assert key not in done and policy[key] == r["chosen"]
        for side in ("baseline", "selected"):
            assert [x["seed"] for x in r[side]] == list(range(37001, 37129))
        done[key] = r
with path.open("a") as f:
    for task, op in policy.items():
        if task in done:
            continue
        def evaluate(code):
            return run(task, code, range(37001, 37129), "cycle034/trial")
        record = dict(task=int(task), chosen=op, baseline=evaluate(""), selected=evaluate(op))
        print(json.dumps(record), file=f, flush=True)
