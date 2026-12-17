"""Learn a stopping policy for the initial Genesis population."""
import csv
import json
import random
import sys
import tempfile
from collections import Counter
from contextlib import ExitStack
from pathlib import Path
from time import monotonic_ns

from runtime.batch import Process, Search, build_pool, TARGETS, HELD_OUT

CAP = 3712
STEPS = (2, 4, 8)


def trial(w, v, seed, policy):
    deadline = monotonic_ns() + 500_000_000
    w.reset(seed, deadline)
    spent, starts, first = 128, 1, 0
    initial = w.score
    states = {}
    generation = 0
    while w.score < 512 and CAP-spent >= 112:
        before, count = w.score, w.count
        size = min(8, (CAP-spent)//112)
        if starts == 1 and generation < 8:
            size = next(t for t in STEPS if t > generation) - generation
        w.advance(size, deadline)
        if monotonic_ns() >= deadline:
            raise TimeoutError("search timeout")
        spent += w.count-count
        generation += size
        if w.score == 512:
            break
        reset = w.score == before
        if starts == 1 and generation in STEPS:
            state = f"{generation}:{int(w.score > initial)}:{w.score//64}"
            states[generation] = state
            if isinstance(policy, dict):
                reset = policy.get(state, generation == 8 and w.score == initial)
            else:
                reset = generation == policy or (policy == 0 and generation == 8 and w.score == initial)
        if reset and CAP-spent >= 1024:
            if not first:
                first = generation
            w.reset(seed+starts, deadline)
            starts += 1
            spent += 128
    if spent > CAP:
        raise ValueError("cap exceeded")
    hit = v.verify(w.genome) if w.score == 512 else 0
    return [hit,spent,first,*[states.get(t,"-") for t in STEPS]]


def collect(task, rule, out):
    writer = csv.writer(out,lineterminator="\n")
    writer.writerow("seed policy hit spent first g2 g4 g8".split())
    base = 1100000 if task in TARGETS else 1200000
    with tempfile.TemporaryDirectory() as d:
        paths = build_pool(d,task)
        for i in range(24):
            seed = base+128*i
            jobs = [0,-1,*STEPS] + (["learn"] if rule is not None else [])
            random.Random(seed).shuffle(jobs)
            with ExitStack() as stack:
                w = Search(paths[0])
                stack.callback(w.close)
                v = Process(paths[1])
                stack.callback(v.close)
                for name in jobs:
                    writer.writerow([seed,name,*trial(w,v,seed,rule if name=="learn" else name)])


def groups(task):
    data = {}
    with Path(__file__).with_name(f"stop_{task}.csv").open() as f:
        for r in csv.DictReader(f):
            group = data.setdefault(int(r["seed"]),{})
            if r["policy"] in group or int(r["spent"]) > CAP:
                raise ValueError("invalid trial")
            group[r["policy"]] = r
    base = 1100000 if task in TARGETS else 1200000
    if set(data) != set(range(base,base+24*128,128)):
        raise ValueError("missing trial")
    for g in data.values():
        for t in STEPS:
            for u in STEPS:
                if u <= t and g[str(t)][f"g{u}"] != g["0"][f"g{u}"]:
                    raise ValueError("prefix mismatch")
    return list(data.values())


def fit(samples):
    future = [int(g["0"]["hit"]) for g in samples]
    rule = {}
    for t in reversed(STEPS):
        margin = Counter()
        for i,g in enumerate(samples):
            key = g["0"][f"g{t}"]
            if key != "-":
                margin[key] += int(g[str(t)]["hit"]) - future[i]
        for key, gain in margin.items():
            if t == 8 and key.startswith("8:0:"):
                if gain > 0:
                    raise ValueError("flat reset must equal baseline")
                diff = sum(int(g["-1"]["hit"])-int(g["0"]["hit"]) for g in samples if g["0"]["g8"] == key)
                if diff > 0:
                    rule[key] = False
            elif gain > 0:
                rule[key] = True
        for i,g in enumerate(samples):
            if rule.get(g["0"][f"g{t}"]) is False:
                future[i] = int(g["-1"]["hit"])
            elif rule.get(g["0"][f"g{t}"]):
                future[i] = int(g[str(t)]["hit"])
    return rule


def report(rule):
    for task in HELD_OUT:
        gs = groups(task)
        for g in gs:
            chosen = next((str(t) for t in STEPS if rule.get(g["0"][f"g{t}"])), "0")
            if chosen == "0" and rule.get(g["0"]["g8"]) is False:
                chosen = "-1"
            if any(g[chosen][k] != g["learn"][k] for k in ("hit","spent","first")):
                raise ValueError("live replay mismatch")
        print(task,[(p,sum(int(g[p]["hit"]) for g in gs),sum(int(g[p]["spent"]) for g in gs))
                    for p in ("0","-1","2","4","8","learn")],Counter(g["learn"]["first"] for g in gs))


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode in ("fit","report"):
        rule = fit([g for task in TARGETS for g in groups(task)])
        print(json.dumps(rule,sort_keys=True))
        if mode == "report":
            report(rule)
    else:
        collect(mode,None if mode in TARGETS else json.load(sys.stdin),sys.stdout)
