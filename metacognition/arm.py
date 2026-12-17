"""Paired Genesis validation on the Oracle host."""
import csv
import json
import random
import sys
import tempfile
from contextlib import ExitStack

from metacognition.horizon import planner, training, transitions
from metacognition.learn import CAPS, trial
from runtime.batch import Process, Search, build_pool

if __name__ == "__main__":
    if sys.argv[1:] == ["fit"]:
        print(json.dumps(transitions(training("poly"))))
        sys.exit()
    rule = planner(json.load(sys.stdin))
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow("seed cap policy starts spent exact ns".split())
    with tempfile.TemporaryDirectory() as d:
        paths = build_pool(d)
        for i in range(16):
            jobs = [(c,p) for c in CAPS for p in ("single","stale8","horizon")]
            random.Random(910+i).shuffle(jobs)
            with ExitStack() as stack:
                w = Search(paths[0])
                stack.callback(w.close)
                v = Process(paths[1])
                stack.callback(v.close)
                for cap, policy in jobs:
                    out.writerow(trial(w,v,100000+128*i,cap,policy,rule)[:7])
