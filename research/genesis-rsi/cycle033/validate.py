"""Run from the Genesis research directory with cycle028/trial built."""
import json
import subprocess
from pathlib import Path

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

def run(task, op):
    seeds = list(range(36001, 36033))
    raw = subprocess.check_output(["taskset", "-c", "0", "cycle028/trial",
        "16", "3", "24", str(task), op, *map(str, seeds)], text=True, timeout=900)
    rows = [line.split() for line in raw.splitlines()]
    assert [int(x[0]) for x in rows] == seeds
    assert all(x[-1].startswith("W=") for x in rows)
    return [dict(seed=int(x[0]), success=x[4]=="65536", work=int(x[-1][2:])) for x in rows]

if __name__ == "__main__":
    dest = Path("cycle033")
    dest.mkdir(exist_ok=True)
    memory = dest / "policy.json"
    if not memory.exists():
        memory.write_text(json.dumps(freeze(), indent=2)+"\n")
    policy = json.loads(memory.read_text())
    assert policy == freeze()
    with (dest / "fresh.jsonl").open("x") as f:
        for task, op in policy.items():
            record = dict(task=int(task), chosen=op, baseline=run(task, ""), selected=run(task, op))
            print(json.dumps(record), file=f, flush=True)
