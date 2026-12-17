"""Estimate next-batch yield from uncensored training trajectories."""
import csv
import random
import sys
import tempfile
from collections import defaultdict
from contextlib import ExitStack
from time import monotonic_ns

from runtime.batch import Process, Search, build_pool

CAPS = (3712, 10880)
POLICIES = ("single", "stale8", "learned")


def fit(rows):
    # A new population pays initialization before its first eight generations.
    stats = defaultdict(lambda: [0, 0])
    for state, hit in rows:
        stats[state][0] += hit
        stats[state][1] += 1
    h, n = stats["new"]
    fresh = (h + 1) / (n + 2)
    rule = {}
    for state, (hits, observations) in stats.items():
        if state != "new":
            estimate = (hits + 8 * fresh) / (observations + 8)
            rule[state] = estimate / 896 < fresh / 1024
    return rule


def trial(w, oracle, seed, cap, policy, rule):
    start = monotonic_ns()
    deadline = start + 500_000_000
    spent = starts = 0
    state = "new"
    trace = []
    while spent + 112 <= cap:
        reset = state == "new" or (cap - spent >= 1024 and (
            (policy == "stale8" and state.startswith("flat")) or
            (policy == "learned" and rule.get(state, False)) or
            (policy == "horizon" and rule(state, cap - spent))))
        if reset:
            w.reset(seed + starts, deadline)
            spent += 128
            starts += 1
            state = "new"
        before, score = w.count, w.score
        size = min(8, (cap - spent) // 112)
        w.advance(size, deadline)
        spent += w.count - before
        trace.append((state, w.score))
        if monotonic_ns() > deadline:
            raise TimeoutError("trial exceeded safety limit")
        if w.score == 512:
            break
        state = ("gain" if w.score > score else "flat") + str(w.score // 64)
    exact = oracle.verify(w.genome) if w.score == 512 else 0
    elapsed = monotonic_ns() - start
    return [seed, cap, policy, starts, spent, exact, elapsed, w.genome.hex(),
            " ".join(f"{k}:{s}" for k, s in trace)]


def observations(rows):
    for row in rows:
        for item in row[-1].split():
            state, score = item.split(":")
            yield state, int(score == "512" and int(row[5]))


def benchmark(target, out):
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow("seed cap policy starts spent exact ns genome trace".split())
    with tempfile.TemporaryDirectory() as directory:
        search, verify = build_pool(directory, target)
        train = []
        rng = random.Random(439)
        for phase in ("train", "test"):
            if phase == "train":
                jobs = [(50000+i, 5504, "train") for i in range(96)]
                rule = {}
            else:
                rule = fit(observations(train))
                print(target, rule, file=sys.stderr)
                jobs = [(60000+128*i, cap, p) for i in range(48)
                        for cap in CAPS for p in POLICIES]
                rng.shuffle(jobs)
            for offset in range(0, len(jobs), 12):
                with ExitStack() as stack:
                    w = Search(search)
                    stack.callback(w.close)
                    oracle = Process(verify)
                    stack.callback(oracle.close)
                    for job in jobs[offset:offset+12]:
                        row = trial(w, oracle, *job, rule)
                        writer.writerow(row)
                        if phase == "train":
                            train.append(row)


if __name__ == "__main__":
    benchmark(sys.argv[1], sys.stdout)
