"""Validate the full randomized schedule and report paired differences."""
import json
import math
from pathlib import Path
from statistics import median

from reproduce.contention import FLAGS, SHA, parse, schedule

EXPECTED = [(i, start, 512, 256, count) for i, (start, count) in enumerate(
    zip([336, 330, 356, 343, 330], [4144, 17248, 8512, 13664, 15344]), 1)]


def validate(lines, arch):
    meta, *rows = map(json.loads, lines)
    if (meta["sha"] != SHA or arch not in meta["host"] or meta["flags"] != FLAGS
            or meta["compiler"] != "g++ (Debian 14.2.0-19) 14.2.0" or meta["seed"] != 804):
        raise ValueError("unexpected source, host, compiler or protocol")
    for row, key in zip(rows, schedule(), strict=True):
        if tuple(row[k] for k in ("block", "pair", "build", "added")) != key:
            raise ValueError("schedule mismatch")
        scores, row["internal"] = parse(row["raw"])
        if scores != EXPECTED or not all(math.isfinite(row[k]) and row[k] > 0
                                         for k in ("wall", "cpu", "internal")):
            raise ValueError("invalid replay")
    return rows


def report(rows):
    print("load1 range", min(r["load"] for r in rows), max(r["load"] for r in rows))
    for name in FLAGS:
        control, busy = [[r for r in rows if r["build"] == name and r["added"] == i]
                         for i in (0, 1)]
        for key in ("internal", "wall", "cpu"):
            a, b = [[r[key]*1000 for r in group] for group in (control, busy)]
            delta = [100*(y/x-1) for x, y in zip(a, b, strict=True)]
            blocks = [round(median(delta[i:i+8]), 2) for i in range(0, 32, 8)]
            print(name, key, "median ms, worst ms, paired %, slower pairs, block %:",
                  *(round(v, 3) for v in (median(a), median(b), max(a), max(b), median(delta))),
                  sum(v > 0 for v in delta), blocks)


if __name__ == "__main__":
    for filename, arch in [("load-x86.jsonl", "x86_64"), ("load-arm.jsonl", "aarch64")]:
        print(arch)
        report(validate(Path(__file__).with_name(filename).read_text().splitlines(), arch))
