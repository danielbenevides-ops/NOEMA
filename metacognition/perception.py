"""Observe only the common search prefix before the third intervention."""
import csv
import sys
import tempfile
from collections import Counter
from contextlib import ExitStack
from pathlib import Path
from statistics import median

from metacognition.selective import branch
from runtime.batch import Search, Process, build_pool, HELD_OUT, PERCEPTION

FEATURES = ("base","unique","entropy","speed","accel","stale")


class Observed(Search):
    def reset(self, seed, deadline):
        self.history = []
        super().reset(seed, deadline)
        if seed == self.initial_seed:
            self.prefix = self.history

    def request(self, command, deadline):
        line, unique, entropy = super().request(command, deadline).rsplit(None, 2)
        self.metrics = int(unique), int(entropy)
        return line

    def receive(self, command, size, deadline):
        super().receive(command, size, deadline)
        self.history.append((self.score, *self.metrics))


def features(history):
    if len(history) < 4:
        return [0]*5
    a,b,c,d = [r[0] for r in history[:4]]
    stale = int(c == d) + int(b == c == d) + int(a == b == c == d)
    return [*history[3][1:],d-c,d-2*c+b,stale]


def collect(task):
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["seed","state","keep","reset","kc","rc",*FEATURES[1:]])
    base = 400000 if task in HELD_OUT else 800000
    with tempfile.TemporaryDirectory() as d:
        paths = build_pool(d, task, telemetry=True)
        for i in range(24):
            seed = base+128*i
            with ExitStack() as stack:
                w = Observed(paths[0])
                stack.callback(w.close)
                v = Process(paths[1])
                stack.callback(v.close)
                # Save initial prefix before later resets replace history.
                result = {}
                w.initial_seed = seed
                for move in (False,True):
                    result[move] = branch(w,v,seed,3,move), w.prefix[:4]
                (s,k,kc), prefix = result[False]
                (t,r,rc), other = result[True]
                if s != t or prefix != other:
                    raise ValueError("prefix mismatch")
                writer.writerow([seed,s,k,r,kc,rc,*features(prefix)])


def data(task):
    with Path(__file__).with_name("sense_"+task+".csv").open() as f:
        return list(csv.DictReader(f))


def fit(rows, feature):
    cut = 0 if feature=="base" else median(int(r[feature]) for r in rows if r["state"]!="none")
    def key(r):
        return r["state"], feature!="base" and int(r[feature]) > cut
    m = Counter()
    for r in rows:
        m[key(r)] += int(r["reset"])-int(r["keep"])
    def decide(r):
        z = m[key(r)]
        return z>0 if z else r["state"].startswith("flat")
    return decide


def score(rows, decide):
    return sum(int(r["reset" if decide(r) else "keep"]) for r in rows)


def report(test=False):
    train = {t:data(t) for t in HELD_OUT}
    allrows = sum(train.values(),[])
    results = {}
    for feature in FEATURES:
        cv = sum(score(train[t],fit([r for u in train if u!=t for r in train[u]],feature))
                 for t in train)
        results[feature] = cv
        print(feature,"ceiling",score(allrows,fit(allrows,feature)),"cv",cv)
    print("selected",max(results,key=results.get))
    if test:
        for task in PERCEPTION:
            rows = data(task)
            print(task, "discordant", sum(r["keep"] != r["reset"] for r in rows),
                  "oracle", sum(max(int(r["keep"]), int(r["reset"])) for r in rows))
            print(task,"fixed",score(rows,lambda r:r["state"].startswith("flat")),
                  [score(rows,fit(allrows,f)) for f in FEATURES])


if __name__ == "__main__":
    name = sys.argv[1]
    if name in ("fit","report"):
        report(name=="report")
    else:
        collect(name)
