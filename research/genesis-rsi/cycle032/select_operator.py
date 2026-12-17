"""Run from the Genesis research directory with cycle028/trial built."""
import json
import subprocess
from pathlib import Path

def stats(rows):
    return sum(r["success"] for r in rows), sum(r["work"] for r in rows)

def run(task, op, seeds):
    seeds = list(seeds)
    raw = subprocess.check_output(["taskset", "-c", "0", "cycle028/trial",
        "16", "3", "24", str(task), op, *map(str, seeds)], text=True, timeout=900)
    rows = [line.split() for line in raw.splitlines()]
    assert [int(x[0]) for x in rows] == seeds
    assert all(x[-1].startswith("W=") for x in rows)
    return [dict(seed=int(x[0]), success=x[4]=="65536", work=int(x[-1][2:])) for x in rows]

def merit(rows):
    successes, work = stats(rows)
    return successes / work

if __name__ == "__main__":
    ops = ["", "%", "(%"]
    with Path("cycle032/selector.jsonl").open("x") as f:
        for task in range(14):
            pilot = {op: run(task, op, range(34001, 34009)) for op in ops}
            chosen = max(ops, key=lambda op: merit(pilot[op]))
            baseline = run(task, "", range(35001, 35065))
            selected = run(task, chosen, range(35001, 35065)) if chosen else baseline
            print(json.dumps(dict(task=task, pilot=pilot, chosen=chosen,
                baseline=baseline, selected=selected,
                pilot_work=sum(stats(rows)[1] for rows in pilot.values()))), file=f, flush=True)
