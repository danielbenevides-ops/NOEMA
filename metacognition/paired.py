"""Paired block bootstrap retaining repeated timings within seed groups."""
import csv
import random
import sys
from collections import defaultdict
from statistics import median

from metacognition.throughput import TEST, BLOCK


def load(paths):
    groups = defaultdict(list)
    seen = set()
    for path in paths:
        with open(path) as stream:
            for row in csv.DictReader(stream):
                rep, seed, block = (int(row[k]) for k in ("repeat", "seed", "block"))
                name = row["policy"]
                key = rep, seed, name
                if (key in seen or rep not in range(3) or name not in TEST
                        or block not in range(12) or seed not in
                        [20000 + 128*(block*BLOCK+i) for i in range(BLOCK)]):
                    raise ValueError("invalid trial key")
                seen.add(key)
                groups[name, block].append(row)
    if len(seen) != 3*96*len(TEST):
        raise ValueError("missing paired observations")
    return groups


def total(rows):
    return (sum(int(r["exact"]) for r in rows),
            sum(int(r["elapsed_ns"]) + int(r["overhead_ns"]) for r in rows))


def compare(paths):
    groups = load(paths)
    totals = {k: total(v) for k, v in groups.items()}
    rng = random.Random(731)
    draws = [rng.choices(range(12), k=12) for _ in range(10000)]

    def speed(name, blocks):
        hits, time = zip(*(totals[name, b] for b in blocks))
        return 1e9 * sum(hits) / sum(time)

    ref = [speed("stale8", d) for d in draws]
    for name in TEST:
        rows = [r for b in range(12) for r in groups[name, b]]
        ratios = sorted(v/speed(name, d) for v, d in zip(ref, draws))
        times = [int(r["elapsed_ns"])/1e6 for r in rows]
        print(name, total(rows), "solves/s", round(speed(name, range(12)), 3),
              "median/max ms", round(median(times), 3), round(max(times), 3),
              "stale8 ratio", round(speed("stale8", range(12))/speed(name, range(12)), 3),
              "95% interval", round(ratios[249], 3), round(ratios[9749], 3),
              "block wins", sum(speed("stale8", [b]) > speed(name, [b]) for b in range(12)),
              "mutations", sum(int(r["mutations"]) for r in rows))


if __name__ == "__main__":
    compare(sys.argv[1:])
