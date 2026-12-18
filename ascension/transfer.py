"""Joint wiring and radius search with frozen-genome transfer."""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache

import numpy as np

from differential import fit_sequence
from spectral import BUDGET, OCTA, SPACE, WIDTH, initialization, mask, neighbors, normalize_rows, rescale

RADII = (1.1, 1.4, 1.7, 2.0)
START = (OCTA, 1.4)
TASKS = ("3", "5", "7", "9", "xor")
MODES = ("fixed", "radius", "wiring", "random", "joint")


def choose(mode, score, rng, start=START, radii=RADII, budget=BUDGET):
    best = start
    seen = {best: score(best)}
    log = []
    for _ in range({"fixed": 0, "radius": 3}.get(mode, budget)):
        if mode in ("joint", "wiring"):
            for code, rho in sorted(seen, key=seen.get, reverse=True):
                moves = [(c, rho) for c in neighbors(code) if (c, rho) not in seen]
                scales = [(code, r) for r in radii if (code, r) not in seen]
                if mode == "joint" and scales and (not moves or rng.random() < .5):
                    moves = scales
                if moves:
                    break
        else:
            codes = SPACE if mode == "random" else (OCTA,)
            moves = [(c, r) for c in codes for r in radii if (c, r) not in seen]
        proposal = moves[rng.integers(len(moves))]
        seen[proposal] = score(proposal)
        if seen[proposal] > seen[best]:
            best = proposal
        log.append([*proposal, seen[proposal]])
    return dict(best=best, valid=seen[best], log=log)


def recurrent(raw, genome):
    code, rho = genome
    return rescale(normalize_rows(raw, mask(code)), rho)[0]


def evaluator(seed, builder=recurrent, length=2048):
    raw, _ = initialization(seed)
    emb, seq, binary = map(np.random.default_rng, np.random.SeedSequence(seed).spawn(5)[2:])
    table = emb.normal(size=(4, WIDTH)).astype('f')
    symbols = seq.integers(4, size=(2, length))
    bits = binary.integers(2, size=(2, length))

    @lru_cache(None)
    def evaluate(genome, task="7"):
        w = builder(raw, genome)
        xor = task == "xor"
        data = bits if xor else symbols
        readout, states, labels = fit_sequence(table[:2] if xor else table, w,
                                              *data, -3 if xor else -int(task), xor=xor)
        scores = states @ readout.T
        if not np.isfinite(scores).all():
            raise ArithmeticError("invalid scores")
        return int(sum(scores.argmax(axis=1) == labels))
    return evaluate


def trial(seed):
    score = evaluator(seed)
    runs = {m: choose(m, score, np.random.default_rng([seed, 91, i]))
            for i, m in enumerate(MODES)}
    test = evaluator(seed + 100)
    for run in runs.values():
        run["test"] = [test(run["best"], t) for t in TASKS]
    return dict(seed=seed, runs=runs)


def summary(rows):
    scores = {}
    for mode in MODES:
        runs = [r["runs"][mode] for r in rows]
        acc = 100 * np.array([r["test"] for r in runs]) / [2045, 2043, 2041, 2039, 2045]
        scores[mode] = acc[:, [0, 1, 3, 4]].mean(axis=1)
        accepted = 0
        for row, run in zip(rows, runs):
            best = row["runs"]["fixed"]["valid"]
            for _, _, count in run["log"]:
                accepted += count > best
                best = max(count, best)
        print(mode, "accepted, radius counts, valid%, tests%, macro%",
              accepted, [sum(r["best"][1] == v for r in runs) for v in RADII],
              np.mean([r["valid"] for r in runs])*100/2041, acc.mean(axis=0), scores[mode].mean())
    for mode in MODES[:-1]:
        d = scores["joint"] - scores[mode]
        boot = np.random.default_rng(447).choice(d, (20000, len(d))).mean(axis=1)
        print("joint vs", mode, d.mean(), d.min(), d.max(), (d > 0).sum(),
              (d == 0).sum(), np.percentile(boot, [2.5, 97.5]))


if __name__ == "__main__":
    if sys.argv[1:] == ["--summary"]:
        summary([json.loads(line) for line in sys.stdin])
    else:
        with ProcessPoolExecutor(4) as pool:
            for row in pool.map(trial, range(400, 420)):
                print(json.dumps(row), flush=True)
