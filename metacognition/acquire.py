"""Online source selection from precollected paired experiments."""
import csv
import json
import random
import sys
from collections import Counter
from pathlib import Path

from metacognition.selective import CAP, collect, delta, rows
from runtime.batch import TARGETS, NOVEL, STRESS

LIMIT = 600000
METHODS = ("random", "round", "thompson")


def acquire(queues, method, seed, budget=LIMIT):
    rng = random.Random(7100+seed)
    hits, pulls, margin = Counter(), Counter(), Counter()
    spent = 0
    order = list(queues)
    rng.shuffle(order)
    while spent + 2*CAP <= budget:
        available = [t for t in order if pulls[t] < len(queues[t])]
        if not available:
            break
        if method == "thompson":
            task = max(available, key=lambda t: rng.betavariate(
                1+hits[t], 1+pulls[t]-hits[t]))
        elif method == "random":
            task = rng.choice(available)
        elif method == "round":
            task = min(available, key=lambda t: pulls[t])
        else:
            raise ValueError(method)
        row = queues[task][pulls[task]]
        cost = int(row["kc"])+int(row["rc"])
        if not 0 < cost <= 2*CAP:
            raise ValueError("bad pair cost")
        spent += cost
        pulls[task] += 1
        hits[task] += abs(delta(row))
        margin[row["state"]] += delta(row)
    return spent, sum(hits.values()), pulls, margin


def fit(out):
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(["depth","seed","method","spent","hits",*TARGETS,"margin"])
    for depth in (2,3):
        for seed in range(32):
            queues = {t:rows(t,depth) for t in TARGETS}
            for q in queues.values():
                random.Random(6100+seed).shuffle(q)
            for method in METHODS:
                cost,hits,pulls,m = acquire(queues,method,seed)
                writer.writerow([depth,seed,method,cost,hits,*[pulls[t] for t in TARGETS],
                                 json.dumps(m,sort_keys=True,separators=(",",":"))])


def read(name):
    with Path(__file__).with_name(name+".csv").open() as f:
        return list(csv.DictReader(f))


def report(tasks=NOVEL, base=500000):
    models = read("acquisition")
    for d in (2,3):
        tests = {t:[r for r in read("novel_"+t) if int(r["depth"]) == d] for t in tasks}
        for group in tests.values():
            if len(group)!=24 or {int(r["seed"]) for r in group} != set(range(base,base+3072,128)):
                raise ValueError("test coverage")
        def score(group, m):
            def action(s):
                return m[s]>0 if m.get(s) else s.startswith("flat")
            return sum(int(r["reset" if action(r["state"]) else "keep"]) for r in group)
        print(d,"fixed",[score(g,{}) for g in tests.values()])
        for method in METHODS:
            runs = [r for r in models if r["method"]==method and int(r["depth"])==d]
            totals = [[score(g,json.loads(r["margin"])) for g in tests.values()] for r in runs]
            print(d,method, "mean cost, hits, pulls",
                  [sum(int(r[k]) for r in runs)/32 for k in ("spent","hits",*TARGETS)],
                  "mean solves",[sum(col)/32 for col in zip(*totals)],
                  "range",min(map(sum,totals)),max(map(sum,totals)))


if __name__ == "__main__":
    name = sys.argv[1]
    if name == "fit":
        fit(sys.stdout)
    elif name == "report":
        report()
    elif name == "stress":
        report(STRESS,600000)
    elif name in NOVEL or name in STRESS:
        collect(name, sys.stdout)
    else:
        raise ValueError(name)
