"""Offline temporal projection experiment. Run from the repository root."""
import argparse
import json
from pathlib import Path
from time import perf_counter_ns

import numpy as np
from scipy.linalg.blas import saxpy


def project(w, states, method):
    """Return all projections. Each invocation starts with a fresh dense anchor."""
    out = np.empty((len(states), w.shape[0]), np.float32)
    for t, x in enumerate(states):
        if method == "dense" or t == 0:
            np.matmul(w, x, out=out[t])
            continue
        changed = np.flatnonzero(x != states[t-1])
        if method == "hybrid" and len(changed) * 16 > x.size:
            np.matmul(w, x, out=out[t])
            continue
        out[t] = out[t-1]
        for j in changed:
            delta = float(x[j]) - float(states[t-1, j])
            saxpy(w[:, j], out[t], a=delta)
    return out


def reservoir(seed):
    """Fixed recurrent features and a ridge-fitted next-byte readout."""
    rng = np.random.default_rng(seed)
    embed = rng.normal(size=(256, 128)).astype('f')
    recurrent = (rng.normal(size=(128, 128)) * .04).astype('f')

    return fit_sequence(embed, recurrent, *[
        np.frombuffer(Path(path).read_bytes(), dtype=np.uint8)
        for path in ("README.md", "ROADMAP.md")
    ])


def fit_sequence(embed, recurrent, train, held, offset=1, xor=False):
    """Fit ridge on a separate sequence. Offset is target index minus state index."""
    width = len(recurrent)
    classes = np.eye(len(embed))

    def encode(tokens):
        start = max(0, -offset)
        stop = len(tokens) - max(0, offset)
        h = np.zeros(width, 'f')
        states = []
        for token in tokens[:stop]:
            h = np.tanh(embed[token] + recurrent @ h)
            states.append(h)
        labels = tokens[start+offset:stop+offset]
        if xor:
            labels = labels ^ tokens[start:stop]
        return np.array(states[start:]), labels

    x, y = encode(train)
    readout = np.linalg.solve(x.T @ x + np.eye(width), x.T @ classes[y])
    held, labels = encode(held)
    return readout.T.astype('f'), held, labels


def synthetic(seed):
    # Same gate dimensions and Gaussian input convention as activation.cpp.
    rng = np.random.default_rng(seed)
    w = rng.standard_normal((11008, 2048), dtype='f')
    w /= np.sqrt(2048)
    for k in (0, 8, 128, 2048):
        x = rng.standard_normal((32, 2048), dtype='f')
        for t in range(1, len(x)):
            keep = rng.choice(2048, 2048-k, replace=False)
            x[t, keep] = x[t-1, keep]
        yield f"synthetic_{k}", w, x, None


def measure(name, seed, weights, x, labels=None):
    if (weights.ndim != 2 or x.ndim != 2 or len(x) < 2 or
            weights.shape[1] != x.shape[1] or not all(weights.shape)):
        raise ValueError("expected W[m,n], states[T>=2,n] with positive m,n")
    if any(a.dtype != np.float32 or not np.isfinite(a).all() for a in (weights, x)):
        raise ValueError("finite float32 arrays required")
    w = np.asfortranarray(weights)
    methods = {"dense_C": (np.ascontiguousarray(w), "dense"),
               "dense_F": (w, "dense"), "incremental": (w, "incremental"),
               "hybrid": (w, "hybrid")}
    counts = np.count_nonzero(x[1:] != x[:-1], axis=1)
    ref = x.astype('d') @ w.astype('d').T
    results = {}
    for key, args in methods.items():
        pred = project(args[0], x, args[1])
        if not np.isfinite(pred).all():
            raise ArithmeticError(f"nonfinite projection: {key}")
        err = np.abs(pred - ref)
        row = results[key] = dict(ns=[], max_abs=float(err.max()),
                                  relative_l2=float(np.linalg.norm(err) /
                                                    max(np.linalg.norm(ref), 1e-30)))
        if labels is not None:
            top = pred.argmax(axis=1)
            row.update(correct=int(sum(top == labels)),
                       disagreements=int(sum(top != ref.argmax(axis=1))))
    order = list(methods)
    rng = np.random.default_rng(seed)
    for _ in range(5):
        rng.shuffle(order)
        for key in order:
            matrix, method = methods[key]
            start = perf_counter_ns()
            pred = project(matrix, x, method)
            results[key]["ns"].append(perf_counter_ns() - start)
    print(json.dumps(dict(case=name, seed=seed, shape=list(w.shape), steps=len(x),
                          changed_mean=float(counts.mean()), changed_max=int(counts.max()),
                          fallback=int(sum(counts * 16 > x.shape[1])), results=results),
                     allow_nan=False), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--trace", help="local npz with W and states for one sequence")
    options = parser.parse_args()
    if options.trace:
        with np.load(options.trace, allow_pickle=False) as data:
            measure("external", 42, data["W"], data["states"])
    else:
        for seed in (42, 137, 911):
            measure("reservoir", seed, *reservoir(seed))
            for name, *args in synthetic(seed):
                measure(name, seed, *args)
