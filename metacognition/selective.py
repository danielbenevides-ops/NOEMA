"""Matched interventions and offline acquisition replay."""
import csv
import random
import sys
import tempfile
from collections import Counter
from contextlib import ExitStack
from fractions import Fraction
from pathlib import Path

from metacognition.learn import trial
from runtime.batch import HELD_OUT, NOVEL, STRESS, TARGETS, Process, Search, build_pool

CAP = 8192


def branch(w, v, seed, depth, reset):
    seen = []

    def choose(state, left):
        seen.append(state)
        if len(seen) <= depth:
            return len(seen) == depth and reset
        return state.startswith("flat")

    row = trial(w, v, seed, CAP, "horizon", choose)
    return (seen[depth-1] if len(seen) >= depth else "none", row[5], row[4])


def collect(task, stream, start=None):
    out = csv.writer(stream, lineterminator="\n")
    out.writerow("seed depth state keep reset kc rc".split())
    base, count = (300000, 36) if task in TARGETS else (600000 if task in STRESS else 500000 if task in NOVEL else 400000, 24)
    if start is not None:
        base = start
    with tempfile.TemporaryDirectory() as d:
        paths = build_pool(d, task)
        for i in range(count):
            seed = base + 128*i
            jobs = [(k,b) for k in (2,3) for b in (False,True)]
            random.Random(seed).shuffle(jobs)
            with ExitStack() as stack:
                w = Search(paths[0])
                stack.callback(w.close)
                v = Process(paths[1])
                stack.callback(v.close)
                results = {(k,b):branch(w,v,seed,k,b) for k,b in jobs}
                for k in (2,3):
                    s,a,c = results[k,False]
                    t,b,e = results[k,True]
                    if s != t or max(c,e) > CAP:
                        raise ValueError("invalid pair")
                    out.writerow([seed,k,s,a,b,c,e])


def rows(task, depth):
    with Path(__file__).with_name(f"select_{task}.csv").open() as f:
        group = [r for r in csv.DictReader(f) if int(r["depth"]) == depth]
    base, count = (300000,36) if task in TARGETS else (400000,24)
    if [int(r["seed"]) for r in group] != [base+128*i for i in range(count)]:
        raise ValueError("incomplete pairing")
    return group


def delta(r):
    return int(r["reset"]) - int(r["keep"])


def select(group):
    pilot = group[:12]
    n = Counter(r["state"] for r in pilot)
    hits = Counter(r["state"] for r in pilot if delta(r))

    def rank(r):
        s = r["state"]
        return Fraction(hits[s]+1, n[s]+2) if s != "none" else Fraction(0)

    return pilot + sorted(group[12:], key=rank, reverse=True)[:12]


def train(depth, active):
    margin = Counter()
    useful = cost = extra = 0
    for task in TARGETS:
        group = rows(task, depth)
        sample = select(group) if active else group[:24]
        for r in sample:
            margin[r["state"]] += delta(r)
            useful += abs(delta(r))
            cost += int(r["kc"]) + int(r["rc"])
        if active:
            chosen = {r["seed"] for r in sample}
            extra += sum(min(int(r["kc"]),128+896*depth) for r in group
                         if r["seed"] not in chosen)
    print(depth, active, useful, cost, extra, dict(margin))
    return margin


def report(test):
    for depth in (2,3):
        rules = [train(depth, active) for active in (False,True)]
        if not test:
            continue
        for task in HELD_OUT:
            scores = Counter()
            for r in rows(task, depth):
                s = r["state"]
                fixed = s.startswith("flat")
                actions = [False, True, fixed] + [
                    m[s] > 0 if m[s] else fixed for m in rules]
                for key, action in zip(("keep","reset","fixed","uniform","select"), actions):
                    scores[key] += int(r["reset" if action else "keep"])
                scores["changed"] += actions[-1] != actions[-2]
                scores["cost"] += int(r["rc" if actions[-1] else "kc"])
            print(task, depth, dict(scores))


if __name__ == "__main__":
    if sys.argv[1] in ("fit","report"):
        report(sys.argv[1] == "report")
    else:
        collect(sys.argv[1], sys.stdout)


def sensitivity():
    """Random acquisition after the same pilot, sampling seed IDs jointly."""
    rng = random.Random(912)
    groups = [rows(t,d) for t in TARGETS for d in (2,3)]
    counts = []
    rates = []
    for _ in range(2000):
        ids = list(range(12)) + rng.sample(range(12,36), 12)
        sample = [g[i] for i in ids for g in groups]
        hits = sum(abs(delta(r)) for r in sample)
        cost = sum(int(r["kc"])+int(r["rc"]) for r in sample)
        counts.append(hits)
        rates.append(hits*1e6/cost)
    print("random mean, range, rate", sum(counts)/len(counts), min(counts),
          max(counts), sum(rates)/len(rates))
