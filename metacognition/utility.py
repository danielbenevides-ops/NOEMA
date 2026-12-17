"""Rank sources by realized change on a separate validation archive."""
import csv
import json
import random
import sys
from collections import Counter
from math import log, sqrt

from metacognition.acquire import LIMIT, read
from metacognition.selective import CAP, collect, delta, rows
from runtime.batch import TARGETS, HELD_OUT, TRANSFER


def action(state, margin):
    return margin > 0 if margin else state.startswith("flat")


def validation(depth):
    advantage = Counter()
    cost = 0
    for t in HELD_OUT:
        for r in rows(t, depth):
            advantage[r["state"]] += delta(r)
            cost += int(r["kc"]) + int(r["rc"])
    return advantage, cost


def learn(queues, advantage, seed, budget=LIMIT):
    order = list(queues)
    random.Random(7100+seed).shuffle(order)
    pulls, costs, gains, margin = Counter(), Counter(), Counter(), Counter()
    flips = 0
    while sum(costs.values()) + 2*CAP <= budget:
        available = [t for t in order if pulls[t] < len(queues[t])]
        if not available:
            break

        def index(t):
            if not pulls[t]:
                return float("inf")
            bonus = sqrt(2*log(sum(pulls.values()))/pulls[t])
            return 2*CAP*gains[t]/costs[t] + bonus

        t = max(available, key=index)
        r = queues[t][pulls[t]]
        price = int(r["kc"]) + int(r["rc"])
        if not 0 < price <= 2*CAP:
            raise ValueError("pair cost")
        pulls[t] += 1
        costs[t] += price
        s = r["state"]
        before = action(s, margin[s])
        margin[s] += delta(r)
        change = int(action(s, margin[s])) - int(before)
        gains[t] += change * advantage[s]
        flips += abs(change)
    return sum(costs.values()), sum(gains.values()), flips, pulls, margin


def fit(out):
    w = csv.writer(out, lineterminator="\n")
    w.writerow(["depth","seed","spent","gain","flips",*TARGETS,"margin"])
    for d in (2,3):
        adv, _ = validation(d)
        for i in range(32):
            queues = {t:rows(t,d) for t in TARGETS}
            for q in queues.values():
                random.Random(6100+i).shuffle(q)
            cost,gain,flips,pulls,m = learn(queues,adv,i)
            w.writerow([d,i,cost,gain,flips,*[pulls[t] for t in TARGETS],json.dumps(m,sort_keys=True)])


def report():
    models = read("acquisition")
    models.extend(dict(r,method="utility") for r in read("utility"))
    for d in (2,3):
        adv,cost = validation(d)
        print("headroom",sum(max(0,v)-int(action(s,0))*v for s,v in adv.items()))
        tests = [[r for r in read("utility_"+t) if int(r["depth"])==d] for t in TRANSFER]
        for group in tests:
            if len(group)!=24 or {int(r["seed"]) for r in group}!=set(range(700000,703072,128)):
                raise ValueError("incomplete test")
        def evaluate(m):
            return [sum(int(r["reset" if action(r["state"],m.get(r["state"],0)) else "keep"])
                        for r in group) for group in tests]
        print(d,"fixed",evaluate({}),"archive cost",cost)
        for method in ("random","round","thompson","utility"):
            group = [r for r in models if int(r["depth"])==d and r["method"]==method]
            scores = [evaluate(json.loads(r["margin"])) for r in group]
            print(method,[sum(c)/32 for c in zip(*scores)],min(map(sum,scores)),max(map(sum,scores)))
            if method=="utility":
                print("cost gain flips", [sum(int(r[k]) for r in group)/32 for k in ("spent","gain","flips")])


if __name__ == "__main__":
    task = sys.argv[1]
    if task == "fit":
        fit(sys.stdout)
    elif task == "report":
        report()
    elif task in TRANSFER:
        collect(task,sys.stdout,700000)
    else:
        raise ValueError(task)
