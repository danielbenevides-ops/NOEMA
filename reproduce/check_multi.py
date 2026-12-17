"""Validate cycle 10 outputs and resample seeds jointly across tasks."""
import json
import math
from pathlib import Path

import numpy as np

from reproduce.check_hybrid import digest, hybrid_row, interval
from reproduce.multitask import ARMS, COMPILER, FLAGS, TASKS, generate10, schedule10

ROOT = Path(__file__).with_name("multi_data")
TARGETS = dict(poly=lambda x,y:(x+1)*(y+1)-1, sum=np.add, product=np.multiply,
               linear=lambda x,y:x+x+x+y, squares=lambda x,y:x*x+y*y,
               mixed=lambda x,y:np.bitwise_xor(x,np.add(x,y)))


def load():
    return {(t,a):(ROOT/f"{t}-{a}.txt").read_text().splitlines(True)
            for t in TASKS for a in ARMS}


def compare_seed(task, seed, full, simple):
    target = TARGETS[task]
    s,g,v,c = hybrid_row(full,target=target)
    t,h,w,d = hybrid_row(simple,simple=True,target=target)
    a,b = [x.split("|") for x in (full,simple)]
    checks = [[q.rsplit(",",1)[0] for q in item[1].split()] for item in (a,b)]
    if (s!=seed or t!=seed or h>g or w>v or [j for j in c if j<=h]!=d
            or a[0].split()[1]!=b[0].split()[1] or (g==h and a[0]!=b[0])
            or checks[0][:len(checks[1])]!=checks[1]):
        raise ValueError("different search prefixes")
    return 128+112*g, int(v), 128+112*h, int(w)


def audit(raw):
    return {task:np.array([compare_seed(task,seed,a,b) for seed,a,b in
             zip(range(8001,8385),raw[task,"full"],raw[task,"simple"],strict=True)]).T
            for task in TASKS}


def timing(raw, lines, arch):
    meta=json.loads(lines[0])
    if (arch not in meta["host"] or meta["compiler"]!=COMPILER or meta["flags"]!=FLAGS
            or meta["hashes"]!={a:digest(generate10(a)) for a in ARMS}):
        raise ValueError("bad host or compiler")
    times={k:[] for k in raw}
    for line,(i,t,a) in zip(lines[1:],schedule10(),strict=True):
        block,task,arm,sec,sha=line.split()
        chunk="".join(raw[t,a][i*16:i*16+16])
        if ((int(block),task,arm)!=(i,t,a) or digest(chunk)!=sha
                or not math.isfinite(float(sec)) or float(sec)<=0):
            raise ValueError("block mismatch")
        times[t,a].append(float(sec))
    return {t:np.array([times[t,a] for a in ARMS]) for t in TASKS}


def report(label, records, clocks):
    a,v,b,w=records
    print(label, "calls / hits / cost (full, simple), earlier stops",
          a.sum(),v.sum(),round(a.sum()/v.sum(),2) if v.sum() else None,
          b.sum(),w.sum(),round(b.sum()/w.sum(),2) if w.sum() else None,(b<a).sum())
    if not w.sum():
        return
    print("saving %",round(100*(1-b.sum()*v.sum()/(a.sum()*w.sum())),3))
    if label=="pooled":
        print("95% CI",100*(1-interval(b,w,a,v)[::-1]))
    for host,(x,y) in clocks.items():
        print(host,"full/simple hits/s, ratio, worst block s",
              *(round(n,5) for n in (v.sum()/x.sum(),w.sum()/y.sum(),
                w.sum()*x.sum()/(v.sum()*y.sum()),x.max(),y.max())))
        if label=="pooled":
            print("95% CI",interval(w.reshape(24,16).sum(1),y,v.reshape(24,16).sum(1),x))


if __name__ == "__main__":
    raw=load()
    by_task=audit(raw)
    hosts={arch:timing(raw,(ROOT/f"{name}.log").read_text().splitlines(),arch)
           for name,arch in (("x86","x86_64"),("arm","aarch64"))}
    for task in TASKS:
        report(task,by_task[task],{k:t[task] for k,t in hosts.items()})
    report("pooled",sum(by_task.values()),{k:sum(t.values()) for k,t in hosts.items()})
    print("Exploratory: excluding sum and product")
    report("pooled",sum(by_task[t] for t in TASKS if t not in ("sum","product")),
           {k:sum(t[q] for q in TASKS if q not in ("sum","product")) for k,t in hosts.items()})
    for task,(a,v,b,w) in by_task.items():
        print(task, "lost seeds", (np.where(v>w)[0]+8001).tolist())
    print("earlier task-seed pairs",sum(int((b<a).sum()) for a,v,b,w in by_task.values()))
