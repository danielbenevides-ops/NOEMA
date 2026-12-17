"""Finite-budget planning from archived, uninterrupted training searches."""
import csv
import random
import sys
import tempfile
from collections import Counter, defaultdict
from contextlib import ExitStack
from functools import lru_cache
from pathlib import Path

from metacognition.learn import CAPS, POLICIES, fit, observations, trial
from runtime.batch import Process, Search, build_pool


def transitions(rows):
    counts = defaultdict(Counter)
    for row in rows:
        if row[2] != "train":
            raise ValueError("training data only")
        steps = [item.split(":") for item in row[-1].split()]
        for j, (state, score) in enumerate(steps):
            if score == "512":
                dest = "hit" if int(row[5]) else "fail"
            elif j + 1 < len(steps):
                dest = steps[j+1][0]
            else:
                continue  # right-censored final state
            counts[state][dest] += 1
    return counts


def planner(counts, tails=None):
    @lru_cache(None)
    def value(state, budget):
        if state == "hit":
            return 1.0
        if state == "fail" or budget < 112:
            return 0.0
        if budget < 896:
            if tails is None:
                return 0.0
            return tails.get(state, tails["new"])[budget // 112]
        keep, reset = options(state, budget)
        # Full batch values already include any partial final generation group.
        return max(keep, reset)

    @lru_cache(None)
    def expect(state, remaining):
        dist = counts.get(state) or counts["new"]
        return sum(n * value(dest, remaining) for dest, n in dist.items()) / sum(dist.values())

    def options(state, budget):
        keep = expect(state, budget - 896)
        reset = expect("new", budget - 1024) if budget >= 1024 else 0
        return keep, reset

    def decide(state, budget):
        keep, reset = options(state, budget)
        return reset > keep + 1e-12
    return decide


def training(task):
    with Path(__file__).with_name(f"learn_{task}.csv").open() as stream:
        return [r for r in csv.reader(stream) if r[2] == "train"]


def benchmark(task, out):
    train = training(task)
    rules = {"learned": fit(observations(train)), "horizon": planner(transitions(train))}
    jobs = [(80000+128*i, cap, p) for i in range(48)
            for cap in CAPS for p in (*POLICIES, "horizon")]
    random.Random(501).shuffle(jobs)
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow("seed cap policy starts spent exact ns genome trace".split())
    with tempfile.TemporaryDirectory() as directory:
        search, verify = build_pool(directory, task)
        for offset in range(0, len(jobs), 12):
            with ExitStack() as stack:
                w = Search(search)
                stack.callback(w.close)
                oracle = Process(verify)
                stack.callback(oracle.close)
                for job in jobs[offset:offset+12]:
                    writer.writerow(trial(w, oracle, *job, rules.get(job[2])))


if __name__ == "__main__":
    benchmark(sys.argv[1], sys.stdout)
