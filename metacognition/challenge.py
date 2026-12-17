"""Generate online paired challenges, rewarding avoidable failures only."""
import csv
import json
import random
import sys
import tempfile
from collections import Counter
from contextlib import ExitStack
from pathlib import Path

from metacognition.selective import CAP, branch
from runtime.batch import PERCEPTION, RESERVED, Search, Process, build_pool

LIMIT = 650000
HEADER = "task seed state keep reset kc rc".split()


def paired(paths, seed):
    with ExitStack() as stack:
        w = Search(paths[0])
        stack.callback(w.close)
        v = Process(paths[1])
        stack.callback(v.close)
        state, keep, kc = branch(w, v, seed, 3, False)
        other, reset, rc = branch(w, v, seed, 3, True)
        if state != other or max(kc, rc) > CAP:
            raise ValueError("invalid paired trial")
        return state, keep, reset, kc, rc


def error(state, keep, reset):
    return int(reset < keep if state.startswith("flat") else keep < reset)


def generate(method, observe, out):
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(HEADER)
    rng = random.Random(1301)
    tasks = list(PERCEPTION)
    pulls, errors = Counter(), Counter()
    spent = 0
    while spent + 2*CAP <= LIMIT:
        if method == "adaptive":
            task = max(tasks, key=lambda t: rng.betavariate(
                1+errors[t], 1+pulls[t]-errors[t]))
        elif method == "cyclic":
            task = min(tasks, key=lambda t: pulls[t])
        else:
            raise ValueError(method)
        seed = 900000 + 128*pulls[task]
        s,k,r,kc,rc = observe(task,seed)
        if not 0 < kc <= CAP or not 0 < rc <= CAP:
            raise ValueError("branch cost")
        pulls[task] += 1
        spent += kc+rc
        errors[task] += error(s,k,r)
        writer.writerow([task,seed,s,k,r,kc,rc])


def run(name):
    with ExitStack() as stack:
        paths = {}
        for task in ([name] if name in RESERVED else PERCEPTION):
            d = stack.enter_context(tempfile.TemporaryDirectory())
            paths[task] = build_pool(d,task)
        if name in RESERVED:
            writer = csv.writer(sys.stdout, lineterminator="\n")
            writer.writerow(HEADER)
            for i in range(24):
                seed = 1000000+128*i
                writer.writerow([name,seed,*paired(paths[name],seed)])
        else:
            generate(name,lambda t,s: paired(paths[t],s),sys.stdout)


def read(name):
    with Path(__file__).with_name("challenge_"+name+".csv").open() as f:
        return list(csv.DictReader(f))


def fit(name):
    margin = Counter()
    for r in read(name):
        if r["task"] not in PERCEPTION:
            raise ValueError("reserved target in training")
        margin[r["state"]] += int(r["reset"])-int(r["keep"])
    return dict(margin)


def report():
    rules = {"fixed":{}}
    for name in ("cyclic","adaptive"):
        rows = read(name)
        rules[name] = fit(name)
        print(name, Counter(r["task"] for r in rows),
              sum(int(r["kc"])+int(r["rc"]) for r in rows),
              sum(error(r["state"],int(r["keep"]),int(r["reset"])) for r in rows),
              rules[name])
    for t in RESERVED:
        rows = read(t)
        if [int(r["seed"]) for r in rows] != [1000000+128*i for i in range(24)]:
            raise ValueError("invalid test seeds")
        for name,m in rules.items():
            hits = cost = changes = 0
            for r in rows:
                s = r["state"]
                default = s.startswith("flat")
                reset = m[s]>0 if m.get(s) else default
                changes += reset != default
                hits += int(r["reset" if reset else "keep"])
                cost += int(r["rc" if reset else "kc"])
            print(t,name,hits,cost,changes)


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "fit":
        print(json.dumps({n:fit(n) for n in ("adaptive","cyclic")},sort_keys=True))
    elif mode == "report":
        report()
    else:
        run(mode)
