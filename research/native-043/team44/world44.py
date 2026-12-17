"""Oracle 0.43 symbolic world model, separate from the byte predictors.

Run next to the team files with rules43.py in the parent or set NOEMA_BASE.
An intervention sets the input x. Only target(x) modulo 3 is observed.
"""
import json
import os
import random
import statistics
import sys
import time
from collections import Counter
from pathlib import Path

sys.path.insert(0, os.environ.get("NOEMA_BASE", str(Path(__file__).resolve().parent.parent)))
from rules43 import P, catalog, table

N = 64
BUDGET = 4


def sense(row):
    return tuple(y % 3 for y in row)


def worlds(family, bank):
    used = set()
    for seed in range(N):
        rng = random.Random(440000 + 1000 * family + seed)
        for _ in range(10000):
            seq = tuple(rng.randrange(5) for _ in range((5, 6, 3)[family]))
            row = table(seq)
            if family == 2:
                a = rng.randrange(1, P)
                row = tuple((x**3 + a) % P for x in row)
            target = sense(row)
            if (target in bank) == (family == 0) and target not in used:
                used.add(target)
                break
        else:
            raise RuntimeError("insufficient distinct targets")
        ids = rng.sample(range(P), P)
        yield target, ids[:12], ids[12:]


def uncertainty(candidates, x):
    # For a uniform prior, minimize the expected survivors after do(X=x).
    counts = Counter(row[x] for row in candidates)
    return sum(v*v for v in counts.values())


def test_episode(bank, pool, answer, curious):
    scores = [0] * len(bank)
    survivors = bank
    available = list(pool)
    for _ in range(BUDGET):
        x = min(available, key=lambda a: uncertainty(survivors, a)) if curious else available[0]
        available.remove(x)
        y = answer(x)
        scores = [s + (row[x] != y) for row, s in zip(bank, scores)]
        best = min(scores)
        survivors = [row for row, s in zip(bank, scores) if s == best]
    return survivors, best


def run():
    start = time.process_time()
    bank = sorted({sense(t) for _, t in catalog()})
    report = dict(hypotheses=len(bank), budget=BUDGET, seeds_per_family=N,
                  test_inputs=P-12, setup_cpu_ms=round((time.process_time()-start)*1000, 3))
    excluded = set(bank)
    for f, name in enumerate(["catalog", "depth6", "cubic"]):
        tasks = list(worlds(f, set(bank)))
        targets = {t for t, _, _ in tasks}
        assert len(targets) == N
        if f:
            assert targets.isdisjoint(excluded)
        excluded.update(targets)
        part = report[name] = {}
        paired = []
        for mode in ["random", "curious"]:
            start = time.process_time()
            hits, mismatches = [], 0
            for target, pool, queries in tasks:
                assert set(pool).isdisjoint(queries)
                chosen, err = test_episode(bank, pool, target.__getitem__, mode == "curious")
                mismatches += int(err > 0)
                pred = [Counter(t[x] for t in chosen).most_common(1)[0][0] for x in queries]
                hits.append(sum(y == target[x] for x, y in zip(queries, pred)))
            paired.append(hits)
            part[mode] = dict(hits=sum(hits), n=N*(P-12), inconsistent=mismatches,
                              cpu_ms=round((time.process_time()-start)*1000, 3))
        diffs = [(b-a)*100/(P-12) for a,b in zip(*paired)]
        part["paired_delta_pp"] = round(statistics.mean(diffs), 4)
        part["paired_se_pp"] = round(statistics.stdev(diffs)/N**0.5, 4)
    return report


if __name__ == "__main__":
    print(json.dumps(run(), sort_keys=True))
