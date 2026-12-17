"""Cycle 9: replay the decisions and audit both native archives."""
import itertools
import json
import math
from pathlib import Path

import numpy as np

from reproduce.check_stagnation import digest, interval, verify
from reproduce.hybrid import COMPILER, FLAGS, MODES, schedule9, source9

ROOT = Path(__file__).with_name("hybrid_data")


def limit(score, gain, diversity):
    return 8 + 8*(gain >= 8) + 8*(score >= 416) + 4*(diversity >= 8)


def hybrid_row(line, *, simple=False, target=None):
    raw, checkpoints = line.split("|")
    fields = raw.split()
    seed, g, success, changes = verify_fields(raw, target)
    start, end = map(int, fields[1:3])
    history = {0:start}
    for step, check in zip(range(16, g+int(end<512), 4), checkpoints.split(), strict=True):
        score, gain, diversity = map(int, check.split(","))
        if not (start <= score <= end and score < 512 and (diversity == 0 if simple else 1 <= diversity <= 16)
                and 0 <= gain <= score-start):
            raise ValueError("checkpoint mismatch")
        for j,value in ((step-16,score-gain),(step,score)):
            if j in history and value != history[j]:
                raise ValueError("inconsistent gain")
            history[j] = value
        last = max([0]+[j for j in changes if j<=step])
        stop = step-last >= limit(score,gain,diversity) or step==96
        if stop != (step==g):
            raise ValueError("wrong restart decision")
    if end<512 and (g not in history or g<16 or history[g]!=end):
        raise ValueError("missing terminal decision")
    history[g] = end
    checkpoints = sorted(history)
    for a,b in zip(checkpoints, checkpoints[1:]):
        increases = sum(a < j <= b for j in changes)
        delta = history[b]-history[a]
        if delta < increases or (not increases and delta):
            raise ValueError("inconsistent score history")
    return seed,g,success,changes


def verify_fields(raw, target=None):
    from reproduce.restart import decode
    from reproduce.check_distinct import independent
    fields = raw.split()
    seed,g,perfect,valid = decode(" ".join(fields[:7]))
    changes = list(map(int,fields[7:]))
    held, full = independent(fields[6], target)
    if (g>96 or changes != sorted(set(changes)) or any(not 1<=s<=g for s in changes)
            or bool(changes) != (int(fields[2])>int(fields[1]))
            or (perfect and g and changes[-1]!=g)
            or held!=int(fields[3]) or int(fields[4])!=(full if perfect else 0)
            or valid!=(full==65536)):
        raise ValueError("invalid hybrid output")
    return seed,g,valid,changes


def audit(raw):
    records = {m:[] for m in MODES}
    for seed, *lines in zip(range(6001,7153), *raw.values(), strict=True):
        group = {}
        for m,line in zip(raw,lines,strict=True):
            s,g,v,changes = hybrid_row(line) if m==-2 else verify(line,m)
            if seed!=s:
                raise ValueError("unexpected seed")
            records[m].append((g,v))
            group[m] = g,changes,line.split("|")[0].split()
        for a,b in itertools.combinations(group.values(),2):
            k = min(a[0],b[0])
            if ([j for j in a[1] if j<=k] != [j for j in b[1] if j<=k]
                    or a[2][1]!=b[2][1] or (a[0]==b[0] and a[2]!=b[2])):
                raise ValueError("divergent common prefix")
    return {m:np.array(rows).T for m,rows in records.items()}


def times(lines,arch,raw):
    meta = json.loads(lines[0])
    if (meta["sha"]!=digest(source9()) or meta["compiler"]!=COMPILER
            or arch not in meta["host"] or meta["flags"]!=FLAGS):
        raise ValueError("metadata mismatch")
    result = {m:[] for m in MODES}
    for line,(block,m) in zip(lines[1:],schedule9(),strict=True):
        i,j,t,sha = line.split()
        chunk = "".join(raw[m][32*block:32*block+32])
        if (int(i)!=block or int(j)!=m or digest(chunk)!=sha
                or not math.isfinite(float(t)) or float(t)<=0):
            raise ValueError("block mismatch")
        result[m].append(float(t))
    return {m:np.array(ts) for m,ts in result.items()}


def load():
    return {m:sum([(ROOT/f"{name}-{part}.txt").read_text().splitlines(True)
                   for part in range(3)],[]) for m,name in MODES.items()}


def main():
    raw = load()
    results = audit(raw)
    h,w = results[-2]
    b = 128+112*h
    for m,(g,v) in results.items():
        a = 128+112*g
        print(MODES[m],"mean/max generations, hits, calls, calls/hit",
              g.mean(),g.max(),v.sum(),a.sum(),a.sum()/v.sum())
        if m!=-2:
            print("hybrid lost/rescued",sum(v>w),sum(w>v),"cost savings %",
                  100*(1-b.sum()*v.sum()/(a.sum()*w.sum())),
                  "CI",100*(1-interval(b,w,a,v)[::-1]))
    for name,arch in (("arm","aarch64"),("x86","x86_64")):
        ts = times((ROOT/f"{name}.log").read_text().splitlines(),arch,raw)
        for m,t in ts.items():
            v = results[m][1]
            print(arch,MODES[m],"seconds, max block, hits/s",t.sum(),t.max(),v.sum()/t.sum())
            if m!=-2:
                print("hybrid rate ratio",w.sum()*t.sum()/(v.sum()*ts[-2].sum()),
                      "CI",interval(w.reshape(36,32).sum(1),ts[-2],v.reshape(36,32).sum(1),t))


if __name__ == "__main__":
    main()
