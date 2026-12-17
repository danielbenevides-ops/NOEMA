"""Two independent timescales with a shared, task-specific readout."""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache

import numpy as np

from transfer import OCTA, START, TASKS, choose, evaluator, mask, normalize_rows, recurrent, rescale

SCALES = tuple((a, b) for a in (0.8, 1.1, 1.4) for b in (1.4, 1.7, 2.0))
SPLIT = (OCTA, (1.4, 1.4))
SHORT = [0, 1, 4]
LAGS = np.array([3, 5, 7, 9, 3])
LIMIT = 1.0


def build(raw, genome):
    if genome == START:
        return recurrent(raw, genome)
    code, pair = genome
    if pair not in SCALES:
        raise ValueError("unknown radius pair")
    pattern = mask(code)[::2, ::2]
    w = np.zeros_like(raw, dtype='f')
    for i, target in enumerate(pair):
        s = slice(48*i, 48*(i+1))
        w[s, s] = rescale(normalize_rows(raw[s, s], pattern), target)[0]
    return w


def utility(acc, fixed):
    if not np.isfinite(acc).all() or not np.isfinite(fixed).all():
        raise ValueError("invalid accuracy")
    if np.any(acc[SHORT] < fixed[SHORT] - LIMIT):
        return -1.
    return float(acc[2:4].mean())


def trial(i):
    seeds = [600+i, 700+i]
    valid = [evaluator(s, build, 1024) for s in seeds]
    records = []

    @lru_cache(None)
    def accuracy(g):
        counts = [[f(g, task) for task in TASKS] for f in valid]
        records.append([g, counts])
        return 100*np.mean(counts, axis=0)/(1024-LAGS)

    fixed = accuracy(START)
    chosen = {"fixed": START, "split": SPLIT}
    logs = {}
    for k, mode in enumerate(("joint", "random")):
        run = choose(mode, lambda g: utility(accuracy(g), fixed),
                     np.random.default_rng([600+i, 95, k]), SPLIT, SCALES, 8)
        logs[mode] = run["log"]
        pool = [SPLIT] + [(c, r) for c, r, _ in run["log"]]
        chosen[mode] = run["best"] if run["valid"] > utility(fixed, fixed) else START
        # Counterfactual ranking on identical proposals, without the guard.
        chosen[mode+"_free"] = max([START]+pool, key=lambda g: accuracy(g)[2:4].mean())

    test = evaluator(800+i, build)
    counts = {m: [test(g, t) for t in TASKS] for m, g in chosen.items()}
    return dict(seeds=seeds, test_seed=800+i, validation=records, logs=logs,
                chosen=chosen, counts=counts)


def summary(rows):
    acc = {m: 100*np.array([r["counts"][m] for r in rows])/(2048-LAGS)
           for m in rows[0]["counts"]}
    for m, x in acc.items():
        diff = x - acc["fixed"]
        print(m, x.mean(axis=0), "long", x[:, 2:4].mean(), "violations",
              (diff[:, SHORT].min(axis=1) < -LIMIT).sum(), "worst", diff[:, SHORT].min(),
              "fixed", sum(r["chosen"][m] == r["chosen"]["fixed"] for r in rows))
    for mode in ("joint", "random"):
        print(mode, "rejected, accepted")
        rejected = accepted = 0
        for r in rows:
            split = np.mean(r["validation"][1][1], axis=0)*100/(1024-LAGS)
            fixed = np.mean(r["validation"][0][1], axis=0)*100/(1024-LAGS)
            best = utility(split, fixed)
            for _, _, v in r["logs"][mode]:
                rejected += v < 0
                accepted += v > best
                best = max(best, v)
        print(rejected, accepted)
    for m in ("fixed", "random", "joint_free"):
        d = (acc["joint"]-acc[m])[:, 2:4].mean(axis=1)
        print("joint vs", m, d.mean(), d.min(), d.max(), (d>0).sum(), (d==0).sum())


if __name__ == "__main__":
    if sys.argv[1:] == ["--summary"]:
        summary([json.loads(line) for line in sys.stdin])
    else:
        with ProcessPoolExecutor(4) as pool:
            for row in pool.map(trial, range(12)):
                print(json.dumps(row), flush=True)
