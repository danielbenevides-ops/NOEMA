"""Audit paired seed results and block timings. NumPy required."""
import hashlib
import json
import math
from pathlib import Path

import numpy as np

from reproduce.check_distinct import independent
from reproduce.stagnation import COMPILER, calibration, choose, read, schedule, trial

ROOT = Path(__file__).with_name("stall")


def digest(raw):
    return hashlib.sha256(raw.encode()).hexdigest()


def verify(line, p):
    seed, g, valid, changes = read(line,p)
    fields = line.split()
    held, full = independent(fields[6])
    if (int(fields[3]) != held or int(fields[4]) != (full if fields[2]=="512" else 0)
            or valid != (full == 65536) or bool(changes) != (int(fields[2]) > int(fields[1]))):
        raise ValueError("invalid elite")
    return seed, g, valid, changes


def paired(raw, best):
    data = []
    for seed, a, b in zip(range(4513,5537), raw[0], raw[best], strict=True):
        s, g, v, events = verify(a,0)
        t, h, w, other = verify(b,best)
        common = min(g,h)
        if (s != seed or t != seed or a.split()[1] != b.split()[1]
                or [i for i in events if i<=common] != [i for i in other if i<=common]
                or (g == h and a != b)):
            raise ValueError("mismatched prefixes")
        data.append((g,v,h,w))
    return np.array(data).T


def timings(lines, arch, best, train, raw):
    meta = json.loads(lines[0])
    if (arch not in meta["host"] or meta["compiler"] != COMPILER or meta["patience"] != best
            or meta["train"] != digest(train) or meta["sha"] != digest(trial())):
        raise ValueError("metadata mismatch")
    times = {0: [], best: []}
    for line, (block,p) in zip(lines[1:],schedule(best),strict=True):
        i, k, seconds, sha = line.split()
        chunk = "".join(raw[p][32*block:32*block+32])
        if (int(i) != block or int(k) != p or digest(chunk) != sha
                or not math.isfinite(float(seconds)) or float(seconds)<=0):
            raise ValueError("invalid block")
        times[p].append(float(seconds))
    return np.array(times[0]),np.array(times[best])


def interval(a,b,c,d):
    # 10000 paired resamples of (a/b)/(c/d) using sums inside each replicate.
    rng = np.random.default_rng(808)
    ratios = []
    for _ in range(100):
        idx = rng.integers(0,len(a),(100,len(a)))
        x,y,z,w = [v[idx].sum(axis=1) for v in (a,b,c,d)]
        if (y*z == 0).any():
            raise ValueError("undefined bootstrap ratio")
        ratios.extend(x*w/(y*z))
    return np.percentile(ratios,[2.5,97.5])


def main():
    train = (ROOT/"calibration.txt").read_text()
    for line in train.splitlines():
        verify(line,-1)
    scores = calibration(train.splitlines())
    best = choose(scores)
    print("calibration patience, calls, hits, cost")
    for p,(calls,hits) in scores.items():
        print(p,calls,hits,round(calls/hits,2) if hits else None)
    print("locked",best)
    raw = {p:(ROOT/name).read_text().splitlines(True)
           for p,name in [(0,"fixed.txt"),(best,"adaptive.txt")]}
    g,v,h,w = paired(raw,best)
    a,b = 128+112*g,128+112*h
    for calls,hits in ((a,v),(b,w)):
        print("calls, hits, calls/hit",calls.sum(),hits.sum(),calls.sum()/hits.sum())
    print("both, lost, rescued, neither", *(int(((v==x)&(w==y)).sum())
                                            for x,y in [(1,1),(1,0),(0,1),(0,0)]))
    print("shorter/equal/longer", (h<g).sum(),(h==g).sum(),(h>g).sum())
    print("savings %",100*(1-b.sum()*v.sum()/(a.sum()*w.sum())),
          "CI",100*(1-interval(b,w,a,v)[::-1]))
    for name,arch in (("x86","x86_64"),("arm","aarch64")):
        x,y = timings((ROOT/(name+".log")).read_text().splitlines(),arch,best,train,raw)
        print(arch,"total s, worst block s, hits/s")
        for t,hits in [(x,v),(y,w)]:
            print(t.sum(),t.max(),hits.sum()/t.sum())
        print("rate ratio", w.sum()*x.sum()/(v.sum()*y.sum()),"CI",
              interval(w.reshape(32,32).sum(1),y,v.reshape(32,32).sum(1),x))


def diagnostic():
    # Secondary analysis uses only the fixed arm and the paired adaptive outcomes.
    fixed = (ROOT/"fixed.txt").read_text().splitlines()
    rows = [read(line,0) for line in fixed]
    for moved in [False,True]:
        remaining = [v for _,g,v,events in rows if g>8 and any(j<=8 for j in events)==moved]
        print("improved by 8",moved,"later hits/at risk",sum(remaining),len(remaining))
    for cap in (10,11):
        cost = sum(128+112*min(cap,g) for _,g,_,_ in rows)
        hits = sum(v and g<=cap for _,g,v,_ in rows)
        print("fixed prefix",cap,"calls, hits",cost,hits)


if __name__ == "__main__":
    main()
    diagnostic()
