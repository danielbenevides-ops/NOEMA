"""Run with Python 3 and NumPy, passing PR 10 and PR 13 checkout roots."""
import csv
import json
from pathlib import Path
import sys
import numpy as np

runtime, neural = map(Path, sys.argv[1:])
policies = "single ucb restart32 restart8 cold step stale8".split()
blocks = {k: np.zeros((12, 2)) for k in policies}
seen, winners = set(), set()
for rep in range(3):
    with (runtime / f"metacognition/timing{rep}.csv").open() as f:
        for row in csv.DictReader(f):
            k, b = row["policy"], int(row["block"])
            seed = int(row["seed"])
            credit = int(row["exact"])
            if (int(row["repeat"]) != rep or (rep, seed, k) in seen or
                    seed not in range(20000+1024*b, 21024+1024*b, 128) or
                    not 0 <= b < 12 or credit not in (0, 1) or
                    credit != int(row["ontime"])):
                raise ValueError(row)
            seen.add((rep, seed, k))
            blocks[k][b] += credit, int(row["elapsed_ns"]) + int(row["overhead_ns"])
            if credit:
                winners.add(row["genome"])
if len(seen) != 2016:
    raise ValueError("missing trial")
x, y = np.indices((256, 256), dtype=np.uint8)
target = x * y + x + y
for key in winners:
    registers = [x, y] + [np.uint8(i) for i in (0, 1, 0, 0, 0, 0)]
    for op, d, s in np.frombuffer(bytes.fromhex(key), dtype='u1').reshape(8, 3).tolist():
        a, b = registers[d % 8], registers[s % 8]
        registers[d % 8] = (np.add, np.bitwise_xor, np.multiply, lambda _, v: v,
                            np.subtract, np.bitwise_and)[op % 6](a, b)
    if not np.all(registers[0] == target):
        raise ValueError(key)
print(len(seen), "rows", len(winners), "distinct exhaustive winners")
draw = np.random.default_rng(7).integers(12, size=(20000, 12))

def rate(a):
    return a[..., 0] * 1e9 / a[..., 1]

def boot(a):
    return rate(a[draw].sum(axis=1))

for k, a in blocks.items():
    print(k, int(a[:, 0].sum()), round(rate(a.sum(axis=0)), 3))
for k, control in [('stale8', 'single'), ('stale8', 'ucb'), ('stale8', 'restart32'), ('ucb', 'single')]:
    a, b = blocks[k], blocks[control]
    interval = np.quantile(boot(a)/boot(b), [.025, .975])
    print(k, control, round(rate(a.sum(0))/rate(b.sum(0)), 3),
          interval.round(3), 'wins', int(sum(rate(a) > rate(b))))

for radius, start in [(1.1, 200), (1.4, 300)]:
    rows = list(map(json.loads, (neural / f"ascension/rho-{radius}.jsonl").read_text().splitlines()))
    if sorted(r["seed"] for r in rows) != list(range(start, start+20)):
        raise ValueError("seed mismatch")
    for policy in ("local", "random"):
        gains = 0
        for r in rows:
            p = r[policy]
            best, score = "103254", p["initial"]
            if len(p["history"]) != 12 or r["target"] != radius or abs(p["rho"]/radius-1)>1e-5:
                raise ValueError(p)
            archive = {best: score}
            for parent, candidate, value, incumbent in p["history"]:
                if (candidate in archive or sorted(candidate) != list("012345") or
                        any(int(v) == j for j, v in enumerate(candidate))):
                    raise ValueError(candidate)
                if policy == "local":
                    def available(key):
                        for i in range(6):
                            for j in range(i):
                                s = list(key)
                                s[i], s[j] = s[j], s[i]
                                if str(i) != s[i] and str(j) != s[j] and ''.join(s) not in archive:
                                    yield ''.join(s)
                    eligible = [k for k in archive if any(available(k))]
                    if (parent not in eligible or candidate not in available(parent) or
                            archive[parent] != max(archive[k] for k in eligible)):
                        raise ValueError(parent)
                archive[candidate] = value
                if value > score:
                    best, score = candidate, value
                    gains += 1
                if incumbent != best:
                    raise ValueError(incumbent)
            if best != p["best"]:
                raise ValueError(best)
        print(radius, policy, gains, "updates", round(np.mean([100*r[policy]["test"]/r["n"] for r in rows]), 3))
