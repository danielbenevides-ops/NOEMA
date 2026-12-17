"""Paired first-intervention learning. Every later decision follows stale8."""
import csv
import json
import random
import sys
import tempfile
from collections import Counter
from contextlib import ExitStack
from pathlib import Path

from metacognition.learn import CAPS, trial
from runtime.batch import HELD_OUT, TARGETS, Process, Search, build_pool


def archive(task):
    with Path(__file__).with_name(f"regret_{task}.csv").open() as f:
        return list(csv.DictReader(f))


def fit():
    margin = Counter()
    for task in TARGETS:
        for r in archive(task):
            if r["state"] != "none":
                margin[r["cap"] + r["state"]] += int(r["reset"]) - int(r["keep"])
    return dict(margin)


def decide(state, cap, margin):
    delta = margin.get(str(cap) + state, 0)
    return delta > 0 if abs(delta) >= 2 else state.startswith("flat")


def attempt(w, v, seed, cap, action, margin):
    seen = []

    def intervene(state, remaining):
        if seen:
            return state.startswith("flat")
        seen.append(state)
        return decide(state, cap, margin) if action is None else action

    row = trial(w, v, seed, cap, "horizon", intervene)
    return (seen or ["none"])[0], row[5], row[4]


def run(task, margin, out):
    test = task in HELD_OUT
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow("seed cap state keep keep_cost reset reset_cost".split() +
                    ("chosen exact spent".split() if test else []))
    with tempfile.TemporaryDirectory() as d:
        paths = build_pool(d, task)
        for i in range(24):
            seed = (220000 if test else 200000) + 128*i
            jobs = [(c,a) for c in CAPS for a in ([False,True,None] if test else [False,True])]
            random.Random(811+i).shuffle(jobs)
            with ExitStack() as stack:
                w = Search(paths[0])
                stack.callback(w.close)
                v = Process(paths[1])
                stack.callback(v.close)
                results = {(c,a):attempt(w,v,seed,c,a,margin) for c,a in jobs}
                for cap in CAPS:
                    keep, reset = results[cap,False], results[cap,True]
                    state = keep[0]
                    if state != reset[0]:
                        raise ValueError("initial states diverged")
                    row = [seed,cap,state,*keep[1:],*reset[1:]]
                    if test:
                        chosen = decide(state,cap,margin)
                        actual = results[cap,None]
                        if actual != results[cap,chosen]:
                            raise ValueError("policy replay mismatch")
                        row.extend([int(chosen),*actual[1:]])
                    writer.writerow(row)


if __name__ == "__main__":
    name = sys.argv[1]
    if name == "fit":
        print(json.dumps(fit(), sort_keys=True))
    else:
        run(name, json.load(sys.stdin) if name in HELD_OUT else {}, sys.stdout)
