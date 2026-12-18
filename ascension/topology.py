"""Paired offline topology comparison. All masks run as dense NumPy arrays."""
import json
from pathlib import Path

import numpy as np

from differential import fit_sequence, project

BLOCK = 16
WIDTH = 6 * BLOCK
SEEDS = range(100, 120)


def masks(rng):
    groups = np.arange(6)
    octa = groups[:, None] // 2 != groups // 2
    # Row = destination. Omit the diagonal and one directed six-cycle.
    cycle = (groups[:, None] - groups) % 6 >= 2
    tile = np.ones((BLOCK, BLOCK), bool)
    base = np.kron(octa, tile)
    return {
        "octa": base,
        "cycle": np.kron(cycle, tile),
        "shuffle": base[:, rng.permutation(WIDTH)],
        "dense": np.ones_like(base),
    }


def initialization(seed):
    weights, wiring = map(np.random.default_rng, np.random.SeedSequence(seed).spawn(2))
    raw = weights.normal(size=(WIDTH, WIDTH))
    return raw, masks(wiring)


def normalize_rows(raw, mask):
    w = raw * mask
    w *= 0.8 / np.linalg.norm(w, axis=1, keepdims=True)
    return w.astype('f')


def matrices(seed):
    raw, patterns = initialization(seed)
    for name, mask in patterns.items():
        yield name, normalize_rows(raw, mask)


def tasks(seed):
    # Independent streams from the two used for weights and mask.
    emb, data = map(np.random.default_rng, np.random.SeedSequence(seed).spawn(4)[2:])
    text = [np.frombuffer(Path(path).read_bytes(), dtype=np.uint8)
            for path in ("README.md", "ROADMAP.md")]
    yield "byte", emb.normal(size=(256, WIDTH)).astype('f'), *text, 1
    symbols = data.integers(0, 4, size=(2, 2048))
    table = emb.normal(size=(4, WIDTH)).astype('f')
    for lag in (3, 5, 7):
        yield f"lag{lag}", table, *symbols, -lag


def trial(seed):
    rows = {}
    networks = dict(matrices(seed))
    for task, embed, train, test, offset in tasks(seed):
        counts = {}
        for name, w in networks.items():
            readout, states, labels = fit_sequence(embed, w, train, test, offset)
            scores = project(readout, states, "dense")
            if not np.isfinite(scores).all():
                raise ArithmeticError((task, seed, name))
            counts[name] = int(np.count_nonzero(scores.argmax(axis=1) == labels))
        rows[task] = dict(n=len(labels), correct=counts)
    return dict(seed=seed, **rows)


def summarize(rows):
    for task in ("byte", "lag3", "lag5", "lag7"):
        scores = {name: np.array([100 * r[task]["correct"][name] / r[task]["n"]
                                  for r in rows])
                  for name in rows[0][task]["correct"]}
        for name, values in scores.items():
            delta = scores["octa"] - values
            print(task, name, "mean, min, octa-minus-control mean/min/max (pp), W/T/L",
                  *(round(x, 4) for x in (values.mean(), values.min(), delta.mean(),
                                          delta.min(), delta.max())),
                  *(int(v.sum()) for v in (delta > 0, delta == 0, delta < 0)))


if __name__ == "__main__":
    import sys
    if sys.argv[1:] == ["--summary"]:
        summarize([json.loads(line) for line in sys.stdin])
    else:
        for seed in SEEDS:
            print(json.dumps(trial(seed)), flush=True)
