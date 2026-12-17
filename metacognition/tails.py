"""Estimate final partial-batch success from training hit offsets."""
import csv
import json
import random
import sys
import tempfile
from contextlib import ExitStack

from metacognition.horizon import planner, training, transitions
from metacognition.learn import trial
from runtime.batch import Process, Search, build_pool


def model(rows):
    counts = transitions(rows)
    hits = {s: [0]*8 for s in counts}
    for r in rows:
        if not int(r[5]):
            continue
        trace = r[-1].split()
        offset, remainder = divmod(int(r[4])-128-896*(len(trace)-1), 112)
        if remainder or not 0 <= offset <= 8 or int(r[3]) != 1:
            raise ValueError("invalid full-trajectory training row")
        state = trace[-1].split(":")[0]
        for k in range(max(1, offset), 8):
            hits[state][k] += 1
    for state, values in hits.items():
        hits[state] = [v/sum(counts[state].values()) for v in values]
    return counts, hits


def benchmark(data, out):
    rules = {"horizon": planner(data[0]), "partial": planner(*data)}
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow("seed cap policy starts spent exact ns".split())
    with tempfile.TemporaryDirectory() as d:
        paths = build_pool(d)
        for i in range(32):
            jobs = [(cap,p) for cap in (2576,3712,10880)
                    for p in ("single","stale8","horizon","partial")]
            random.Random(620+i).shuffle(jobs)
            with ExitStack() as stack:
                w = Search(paths[0])
                stack.callback(w.close)
                v = Process(paths[1])
                stack.callback(v.close)
                for cap, name in jobs:
                    policy = "horizon" if name == "partial" else name
                    row = trial(w,v,120000+128*i,cap,policy,rules.get(name))
                    row[2] = name
                    writer.writerow(row[:7])


if __name__ == "__main__":
    if sys.argv[1:] == ["fit"]:
        print(json.dumps(model(training("poly"))))
    else:
        benchmark(json.load(sys.stdin), sys.stdout)
