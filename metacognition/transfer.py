"""Paired bootstrap transfer with abstention."""
import csv
import json
import random
import sys
import tempfile
from contextlib import ExitStack
from functools import lru_cache

from metacognition.horizon import planner, training
from metacognition.learn import CAPS, trial
from metacognition.tails import model
from runtime.batch import Process, Search, TARGETS, build_pool


def gate(support, consensus, matches):
    if support < 8:
        return "sparse"
    if not consensus:
        return "conflict"
    if matches < 26:
        return "unstable"
    return "accept"


def transfer(data, target):
    a, b = [data[t] for t in TARGETS if t != target]
    if [r[0] for r in a] != [r[0] for r in b] or len(a) != 96:
        raise ValueError("unpaired training trajectories")
    pooled = planner(*model(a+b))
    models = [model(rows) for rows in (a,b)]
    individual = [planner(*m) for m in models]
    rng = random.Random(710)
    ensemble = []
    for _ in range(32):
        indices = rng.choices(range(96), k=96)
        ensemble.append(planner(*model([rows[i] for rows in (a,b) for i in indices])))

    @lru_cache(None)
    def classify(state, budget):
        vote = pooled(state, budget)
        support = min(sum(m[0].get(state, {}).values()) for m in models)
        consensus = all(p(state, budget) == vote for p in individual)
        matches = sum(p(state, budget) == vote for p in ensemble)
        return vote, gate(support, consensus, matches)
    return pooled, classify


def benchmark(data, target, out):
    pooled, classify = transfer(data, target)
    local = planner(*model(data[target]))
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow("seed cap policy starts spent exact ns accept sparse conflict unstable changed".split())
    with tempfile.TemporaryDirectory() as d:
        paths = build_pool(d, target)
        for i in range(24):
            jobs = [(c,p) for c in CAPS for p in ("single","stale8","local","pool","guard")]
            random.Random(710+i).shuffle(jobs)
            with ExitStack() as stack:
                w = Search(paths[0])
                stack.callback(w.close)
                v = Process(paths[1])
                stack.callback(v.close)
                for cap, name in jobs:
                    stats = dict.fromkeys(("accept","sparse","conflict","unstable","changed"), 0)

                    def guarded(state, budget):
                        vote, reason = classify(state, budget)
                        stats[reason] += 1
                        action = vote if reason == "accept" else state.startswith("flat")
                        stats["changed"] += int(action != vote)
                        return action

                    rules = {"local": local, "pool": pooled, "guard": guarded}
                    policy = "horizon" if name in rules else name
                    row = trial(w,v,150000+128*i,cap,policy,rules.get(name))
                    row[2] = name
                    writer.writerow(row[:7]+list(stats.values()))


if __name__ == "__main__":
    if sys.argv[1] == "fit":
        print(json.dumps({t:[[r[j] for j in (0,3,4,5,8)] for r in training(t)]
                          for t in TARGETS}, separators=(",",":")))
    else:
        data = {t:[[seed,5504,"train",starts,cost,hit,trace]
                   for seed,starts,cost,hit,trace in rows]
                for t,rows in json.load(sys.stdin).items()}
        benchmark(data, sys.argv[1], sys.stdout)
