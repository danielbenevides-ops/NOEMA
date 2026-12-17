"""Search ordered partitions of 96 recurrent units, using held-out weights."""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from itertools import combinations

import numpy as np

from multiscale import LAGS, SHORT, utility
from transfer import OCTA, TASKS, evaluator, mask, normalize_rows, rescale


def widths(cuts):
    edges = (0, *cuts, 96)
    return tuple(b-a for a, b in zip(edges, edges[1:]))


SPACE = tuple(widths(cuts) for n in range(4)
              for cuts in combinations((24, 48, 72), n))
FIXED = (96,)


def build(raw, genome):
    if genome not in SPACE:
        raise ValueError("invalid layout")
    out = np.zeros_like(raw, dtype='f')
    start = 0
    for width in genome:
        s = slice(start, start + width)
        pattern = np.kron(mask(OCTA)[::16, ::16], np.ones((width//6, width//6), bool))
        out[s, s] = rescale(normalize_rows(raw[s, s], pattern), 1.4)[0]
        start += width
    return out


def nearby(a, b):
    return len(set(np.cumsum(a)) ^ set(np.cumsum(b))) == 1


def search(score, seed, local):
    rng = np.random.default_rng([seed, int(local)])
    archive = {FIXED: score(FIXED)}
    for _ in range(4):
        for parent in sorted(archive, key=archive.get, reverse=True):
            opts = [g for g in SPACE if g not in archive and (not local or nearby(g, parent))]
            if opts:
                break
        child = opts[rng.integers(len(opts))]
        archive[child] = score(child)
    return max(archive, key=archive.get), [SPACE.index(g) for g in archive]


def trial(i):
    validators = [evaluator(seed+i, build, 1024) for seed in (900, 1000)]
    records = {}

    @lru_cache(None)
    def accuracy(g):
        counts = [[f(g, t) for t in TASKS] for f in validators]
        records[SPACE.index(g)] = counts
        return 100*np.mean(counts, axis=0)/(1024-LAGS)

    baseline = accuracy(FIXED)

    def score(g):
        return utility(accuracy(g), baseline)

    selected = {"fixed": FIXED, "split": (48, 48)}
    logs = {}
    for name in ("local", "random"):
        selected[name], logs[name] = search(score, 900+i, name == "local")
    test = evaluator(1100+i, build)
    counts = {k: [test(g, t) for t in TASKS] for k, g in selected.items()}
    return dict(i=i, validation=records, logs=logs, selected=selected, counts=counts)


def summary(rows):
    scores = {m: 100*np.array([r['counts'][m] for r in rows])/(2048-LAGS)
              for m in rows[0]['counts']}
    for mode, x in scores.items():
        print(mode, x.mean(axis=0), x[:, 2:4].mean(),
              "short failures", ((x-scores['fixed'])[:, SHORT].min(axis=1) < -1).sum())
        if mode in ('random', 'local'):
            accepted = blocked = changed = 0
            for r in rows:
                values = [100*np.mean(r['validation'][str(j)], axis=0)/(1024-LAGS)
                          for j in r['logs'][mode]]
                best = utility(values[0], values[0])
                for acc in values[1:]:
                    v = utility(acc, values[0])
                    accepted += v > best
                    blocked += v < 0
                    best = max(best, v)
                changed += r['selected'][mode] != [96]
            print("accepted, blocked, changed", accepted, blocked, changed)
    for mode in ("fixed", "random", "split"):
        d = (scores['local'] - scores[mode])[:, 2:4].mean(axis=1)
        print("vs", mode, d.mean(), d.min(), d.max(), (d>0).sum(), (d==0).sum())


if __name__ == "__main__":
    if sys.argv[1:] == ["--summary"]:
        summary([json.loads(line) for line in sys.stdin])
    else:
        with ProcessPoolExecutor(4) as pool:
            for row in pool.map(trial, range(16)):
                print(json.dumps(row, separators=(',', ':')), flush=True)
