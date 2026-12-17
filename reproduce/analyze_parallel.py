"""Validate each timed batch before computing matched speedups."""
import json
import math
from pathlib import Path
from statistics import median

from reproduce.parallel import COMPILER, EXPECTED, FLAGS, MODES, SHA, parse, schedule


def validate(lines, arch):
    meta, *rows = map(json.loads, lines)
    if (meta["compiler"], meta["sha"], meta["flags"], meta["seed"]) != (
            COMPILER, SHA, FLAGS["native"], 805) or arch not in meta["host"]:
        raise ValueError("metadata mismatch")
    groups = []
    for r, (block, i, mode) in zip(rows, schedule(), strict=True):
        cpus = [i % 2, 1-i % 2 if mode == "split" else i % 2]
        if (r["block"], r["i"], r["mode"], r["cpus"]) != (block, i, mode, cpus):
            raise ValueError("unexpected order or placement")
        if len(r["raw"]) != 2 or any(parse(raw)[0] != EXPECTED for raw in r["raw"]):
            raise ValueError("worker mismatch")
        if not all(math.isfinite(r[k]) and r[k] > 0 for k in ("wall", "cpu")):
            raise ValueError("invalid timing")
        if len(groups) == block*6+i:
            groups.append({})
        groups[-1][mode] = r
    return groups


def summarize(groups):
    for mode in MODES:
        wall = [g[mode]["wall"] for g in groups]
        cpu = [g[mode]["cpu"] for g in groups]
        speed = [g["serial"]["wall"]/g[mode]["wall"] for g in groups]
        blocks = [round(median(speed[i:i+6]), 3) for i in range(0, 36, 6)]
        print(mode, "wall median/max ms", round(median(wall)*1000, 3), round(max(wall)*1000, 3),
              "CPU ms", round(median(cpu)*1000, 3), "speedup", round(median(speed), 4),
              "wins", sum(x > 1 for x in speed), "blocks", blocks)
    load = [r["load"] for g in groups for r in g.values()]
    print("load range", min(load), max(load))


if __name__ == "__main__":
    for suffix, arch in (("x86", "x86_64"), ("arm", "aarch64")):
        print(arch)
        path = Path(__file__).with_name(f"parallel-{suffix}.jsonl")
        summarize(validate(path.read_text().splitlines(), arch))
