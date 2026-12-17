"""Offline, degree-preserving search. Genomes encode missing source blocks."""
import argparse
import itertools
import json
import sys

import numpy as np

from differential import fit_sequence, project
from topology import BLOCK, WIDTH, initialization, normalize_rows

OCTA = "103254"
SPACE = tuple("".join(p) for p in itertools.permutations("012345")
              if all(i != int(j) for i, j in enumerate(p)))
BUDGET = 12
RADIUS = 1.1
GRID = (0.5, 0.8, RADIUS, 1.4)
COHORTS = {RADIUS: range(200, 220), 1.4: range(300, 320)}
LAG = 7
LENGTH = 2048


def mask(code):
    if code not in SPACE:
        raise ValueError("expected a six-block derangement")
    graph = ~np.eye(6, dtype=bool)
    graph[np.arange(6), list(map(int, code))] = False
    return np.kron(graph, np.ones((BLOCK, BLOCK), bool))


def neighbors(code):
    for a, b in itertools.combinations(range(6), 2):
        p = list(code)
        p[a], p[b] = p[b], p[a]
        child = "".join(p)
        if child in SPACE:
            yield child


def radius(w):
    return float(np.abs(np.linalg.eigvals(w.astype('d'))).max())


def rescale(w, target):
    rho = radius(w)
    if not np.isfinite([rho, target]).all() or min(rho, target) <= 0:
        raise ValueError("positive finite radii required")
    result = (w.astype('d') * (target / rho)).astype('f')
    actual = radius(result)
    if not np.isclose(actual, target, rtol=1e-5, atol=0):
        raise ArithmeticError("spectral radius outside tolerance")
    return result, actual


def search(score, rng, local, budget=BUDGET):
    """Strict improvement, immutable incumbent on rejection, no repeated scores."""
    if not 0 <= budget < len(SPACE):
        raise ValueError("budget exceeds unique alternatives")
    best = OCTA
    archive = {best: score(best)}
    history = []
    for _ in range(budget):
        parent = None
        if local:
            # Prefer incumbent, then best archived node with unexplored neighbors.
            for parent in sorted(archive, key=archive.get, reverse=True):
                options = [c for c in neighbors(parent) if c not in archive]
                if options:
                    break
            else:
                raise RuntimeError("mutation neighborhood exhausted")
        else:
            options = [c for c in SPACE if c not in archive]
        code = options[rng.integers(len(options))]
        archive[code] = score(code)
        if archive[code] > archive[best]:
            best = code
        history.append([parent, code, archive[code], best])
    return dict(initial=archive[OCTA], history=history, best=best)


def correct(w, embed, train, held):
    readout, states, labels = fit_sequence(embed, w, train, held, -LAG)
    scores = project(readout, states, "dense")
    if not np.isfinite(scores).all():
        raise ArithmeticError("nonfinite readout")
    return int(np.count_nonzero(scores.argmax(axis=1) == labels))


def experiment(seed, target_radius):
    raw, patterns = initialization(seed)
    streams = np.random.SeedSequence(seed).spawn(8)[2:]
    emb, training, validation, testing, mutation, random = map(np.random.default_rng, streams)
    table = emb.normal(size=(4, WIDTH)).astype('f')
    train = training.integers(4, size=LENGTH)
    valid = validation.integers(4, size=LENGTH)

    def network(code):
        return rescale(normalize_rows(raw, mask(code)), target_radius)

    def fitness(code):
        return correct(network(code)[0], table, train, valid)

    runs = {"local": search(fitness, mutation, True),
            "random": search(fitness, random, False)}
    # Generate the final test sequence only after both searches have stopped.
    test = testing.integers(4, size=LENGTH)
    for run in runs.values():
        w, run["rho"] = network(run["best"])
        run["test"] = correct(w, table, train, test)

    sweep = {}
    for name, pattern in patterns.items():
        base = normalize_rows(raw, pattern)
        series = [[radius(base), correct(base, table, train, test)]]
        for target in GRID:
            w, rho = rescale(base, target)
            series.append([rho, correct(w, table, train, test)])
        sweep[name] = series
    return dict(seed=seed, target=target_radius, n=LENGTH-LAG, sweep=sweep, **runs)


def summarize(rows):
    target_radius = rows[0]["target"]
    if any(r["target"] != target_radius for r in rows):
        raise ValueError("summarize each cohort separately")

    def percentages(counts):
        return np.array(counts) * 100 / np.array([r["n"] for r in rows])

    for name in rows[0]["sweep"]:
        for j, target in enumerate(("base", *GRID)):
            rho, counts = zip(*(r["sweep"][name][j] for r in rows))
            acc = percentages(counts)
            print(name, target, "mean rho, mean/min accuracy",
                  *(round(x, 5) for x in (np.mean(rho), acc.mean(), acc.min())))
    scores = {"octa": percentages([r["sweep"]["octa"][1+GRID.index(target_radius)][1]
                                   for r in rows])}
    for key in ("local", "random"):
        runs = [r[key] for r in rows]
        scores[key] = percentages([run["test"] for run in runs])
        accepted = sum(code == best for run in runs
                       for _, code, _, best in run["history"])
        gains = percentages([max([run["initial"]] + [h[2] for h in run["history"]])
                             - run["initial"] for run in runs])
        print(key, "accepted, validation gain pp, test mean/min",
              accepted, gains.mean(), scores[key].mean(), scores[key].min())
    for a, b in (("local", "random"), ("local", "octa"), ("random", "octa")):
        delta = scores[a] - scores[b]
        boot = np.random.default_rng(447).choice(delta, size=(20000, len(delta)))
        print("paired bootstrap 95%", np.percentile(boot.mean(axis=1), [2.5, 97.5]))
        print(a, b, "mean/min/max pp, W/T/L", delta.mean(), delta.min(), delta.max(),
              *(int(v.sum()) for v in (delta > 0, delta == 0, delta < 0)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--summary", action="store_true")
    mode.add_argument("--radius", type=float, choices=list(COHORTS))
    args = parser.parse_args()
    if args.summary:
        summarize([json.loads(line) for line in sys.stdin])
    else:
        for seed in COHORTS[args.radius]:
            print(json.dumps(experiment(seed, args.radius), allow_nan=False), flush=True)
