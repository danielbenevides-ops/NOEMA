"""Audit archive, summarize curves and bootstrap test-set cost reductions."""
import hashlib
import json
import math
from pathlib import Path

import numpy as np

from reproduce.check_distinct import independent
from reproduce.restart import CAPS, COMPILER, choose, decode, source, totals

ROOT = Path(__file__).parent


def audit(trace):
    rows = []
    for seed, line in zip(range(2001,3025), trace.splitlines(), strict=True):
        actual, g, perfect, valid = decode(line)
        held, full = independent(line.split()[-1])
        if (seed != actual or (not perfect and g != 2000)
                or int(line.split()[3]) != held or int(line.split()[4]) != (full if perfect else 0)
                or valid != (full == 65536)):
            raise ValueError("invalid trace")
        rows.append((actual, g, perfect, valid))
    return rows[:512], rows[512:]


def timing(lines, trace, test, best, arch):
    lock, header, *data = lines
    meta = json.loads(header)
    if (lock != f"locked {best}" or meta["selected"] != best or arch not in meta["host"]
            or meta["compiler"] != COMPILER or meta["trace"] != hashlib.sha256(trace.encode()).hexdigest()
            or meta["source"] != hashlib.sha256(source().encode()).hexdigest()):
        raise ValueError("wrong trace or compiler")
    times, digests = {}, {}
    for line in data:
        r = json.loads(line)
        key = r["offset"], r["cap"]
        t = r["seconds"]
        if key in times or not math.isfinite(t) or t <= 0:
            raise ValueError("duplicate or invalid timing")
        times[key], digests[key] = t, r["digest"]
    caps = sorted({96, 2000, best})
    if set(times) != {(i,c) for i in range(0,512,32) for c in caps}:
        raise ValueError("missing timing")
    for c in caps:
        ts = [times[i,c] for i in range(0,512,32)]
        hits = totals(test,c)[1]
        print(arch,c,"seconds, max block, seconds/hit, hits/s",
              *(round(x,5) for x in (sum(ts),max(ts),sum(ts)/hits,hits/sum(ts))))
    # Resample matched blocks, preserving the hit counts of their actual seeds.
    idx = np.random.default_rng(808).integers(0,16,size=(10000,16))
    def rate(c):
        h = np.array([totals(test[i:i+32],c)[1] for i in range(0,512,32)])
        t = np.array([times[i,c] for i in range(0,512,32)])
        return h.sum()/t.sum(), h[idx].sum(axis=1)/t[idx].sum(axis=1)
    selected, samples = rate(best)
    for c in (96,2000):
        baseline, resampled = rate(c)
        print(arch, "rate ratio vs", c, round(selected/baseline,4),
              np.percentile(samples/resampled,[2.5,97.5]))
    return digests


def bootstrap(test, best, baseline):
    # Resample identical seed indices for both policies. Keep the selected cap fixed.
    def costs(cap):
        return np.array([[128+112*min(g,cap), int(g<=cap and valid and perfect)]
                         for _,g,perfect,valid in test])
    rng = np.random.default_rng(807)
    a, b = costs(best), costs(baseline)
    savings = []
    for _ in range(100):
        idx = rng.integers(0,len(test),size=(100,len(test)))
        ac, ah = a[idx].sum(axis=1).T
        bc, bh = b[idx].sum(axis=1).T
        if np.any(ah==0) or np.any(bh==0):
            raise ValueError("undefined bootstrap ratio")
        savings.extend(100*(1-(ac*bh)/(bc*ah)))
    return np.percentile(savings,[2.5,97.5])


if __name__ == "__main__":
    trace = (ROOT/"restart-trace.txt").read_text()
    train, test = audit(trace)
    best = choose(train)
    print("selected", best, "training-perfect failures", sum(p and not v for _,_,p,v in train+test))
    print("cap | train hits cost/hit | test hits cost/hit | test evaluations")
    for c in CAPS:
        a,b = totals(train,c)
        x,y = totals(test,c)
        print(c,b,round(a/b,2) if b else "-",y,round(x/y,2) if y else "-",x)
    for c in (96,2000):
        print("paired cost savings CI vs",c,bootstrap(test,best,c))
    records = [timing((ROOT/f"restart-{suffix}.log").read_text().splitlines(),trace,test,best,arch)
               for suffix,arch in (("x86","x86_64"),("arm","aarch64"))]
    if records[0] != records[1]:
        raise ValueError("different direct reruns across hosts")
