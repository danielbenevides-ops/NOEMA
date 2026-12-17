"""Validate per-worker assignments and independently replay final genomes."""
import hashlib
import json
import math
from pathlib import Path
from statistics import median

import numpy as np

from reproduce.distinct import COMPILER, FLAGS, SHA, generate, schedule


def independent(hexcode, target=None):
    genome = bytes.fromhex(hexcode)
    if len(genome) != 24:
        raise ValueError("wrong genome size")
    x, y = np.indices((256, 256), dtype=np.uint8)
    zero = np.zeros_like(x)
    regs = [x, y, zero, np.ones_like(x), zero, zero, zero, zero]
    ops = (np.add, np.bitwise_xor, np.multiply, lambda a, b: b, np.subtract, np.bitwise_and)
    for pos in range(0, 24, 3):
        op, dst, src = genome[pos:pos+3]
        d = dst % 8
        regs[d] = ops[op % 6](regs[d], regs[src % 8])
    expected = (x + 1) * (y + 1) - 1 if target is None else target(x, y)
    match = regs[0] == expected
    return int(match[16:32, 16:32].sum()), int(match.sum())


def validate(lines, arch):
    meta, *rows = map(json.loads, lines)
    if (meta["compiler"] != COMPILER or arch not in meta["host"] or meta["sha"] != SHA
            or meta["trial"] != hashlib.sha256(generate().encode()).hexdigest()
            or meta["flags"] != FLAGS):
        raise ValueError("metadata mismatch")
    records, times = {}, {1: [], 2: []}
    for row, (index, workers) in zip(rows, schedule(), strict=True):
        if (row["index"], row["workers"], len(row["raw"])) != (index, workers, workers):
            raise ValueError("worker schedule mismatch")
        if not math.isfinite(row["wall"]) or row["wall"] <= 0:
            raise ValueError("invalid duration")
        times[workers].append(row["wall"])
        first = 1001 + 8*index
        for k, raw in enumerate(row["raw"]):
            for seed, line in zip(range(first+k, first+8, workers), raw.splitlines(), strict=True):
                *fields, code = line.split()
                actual, start, end, held, full, count = map(int, fields)
                if actual != seed or not 0 <= start <= end <= 512 or count != 96*112:
                    raise ValueError("seed or budget mismatch")
                if seed in records and records[seed] != line:
                    raise ValueError("different outputs by placement")
                if (held, full) != independent(code):
                    raise ValueError("independent evaluator disagrees")
                records[seed] = line
    return records, times


def summarize(records, times):
    fields = [line.split() for line in records.values()]
    hits = [r for r in fields if r[4] == "65536"]
    print("seeds, training, held, exhaustive, unique hit genomes", len(fields),
          sum(r[2] == "512" for r in fields), sum(r[3] == "256" for r in fields),
          len(hits), len({r[-1] for r in hits}))
    for n, t in times.items():
        print(n, "workers: total s, median/max ms, exhaustive hits/s",
              *(round(v, 4) for v in (sum(t), median(t)*1000, max(t)*1000, len(hits)/sum(t))))
    ratios = [a/b for a, b in zip(times[1], times[2], strict=True)]
    print("paired median, wins, total time ratio", median(ratios),
          sum(v > 1 for v in ratios), sum(times[1])/sum(times[2]))


if __name__ == "__main__":
    reference = None
    for suffix, arch in (("x86", "x86_64"), ("arm", "aarch64")):
        path = Path(__file__).with_name(f"distinct-{suffix}.jsonl")
        results, times = validate(path.read_text().splitlines(), arch)
        if reference is not None and results != reference:
            raise ValueError("different outputs across hosts")
        reference = results
        print(arch)
        summarize(results, times)
