"""Read cycle 13 live output on stdin. Independent low-byte interpreter."""
import sys
from statistics import median
from collections import defaultdict

results = defaultdict(list)
times = {}
hits = {}
for line in sys.stdin:
    kind, task, *fields = line.split()
    if kind == "hits":
        seed,mode,count,*prior = fields
        key = task,int(seed),mode
        earlier = int(prior[0]) if prior else 0
        if key in hits or not 0 <= earlier <= int(count) <= 7296:
            raise ValueError(line)
        hits[key] = int(count),earlier
        continue
    if kind == "time":
        block, mode, ns, us = fields
        key = task, mode, int(block)
        if key in times:
            raise ValueError(key)
        times[key] = int(ns)/1e6, int(us)/1e3
        continue
    seed, initial, final, held, count, genome, digest = fields
    code = bytes.fromhex(genome)
    if kind != 'seed' or len(code) != 24 or int(count) != 7168:
        raise ValueError(line)
    correct = subset = 0
    for x in range(256):
        for y in range(256):
            r = [x,y,0,1,0,0,0,0]
            for k in range(0,24,3):
                op, d, s = code[k:k+3]
                a, b = r[d%8], r[s%8]
                r[d%8] = (a+b,a^b,a*b,b,a-b,a&b)[op%6] & 255
            expected = dict(poly=(x+1)*(y+1)-1, square=x*x+2*x*y+y*y,
                            xor=(x+y)^(x*y))[task]
            if r[0] == expected % 256:
                correct += 1
                subset += 16 <= x < 32 and 16 <= y < 32
    if subset != int(held):
        raise ValueError(line)
    results[task].append((int(seed),int(final)==512,subset==256,correct==65536))
    print(task,seed,correct)

if len(hits)!=108 or len(times)!=72 or set(results)!={"poly","square","xor"}:
    raise ValueError("incomplete")
for task, entries in results.items():
    if sorted(r[0] for r in entries)!=list(range(940001,940013)):
        raise ValueError("seeds")
    for mode in ("reuse","raw","plans"):
        print(task,mode,"hits, prior (0 placeholder for reuse)",
              *[sum(hits[task,r[0],mode][i] for r in entries) for i in (0,1)])
    print(task,"train/held/full",*[sum(r[i] for r in entries) for i in (1,2,3)])
    for i,clock in enumerate(("wall","cpu")):
        values={m:[times[task,m,j][i] for j in range(6)] for m in ("original","reuse","raw","plans")}
        for m,a in values.items():
            print(clock,m,round(median(a),4),max(a))
        a,b=values["reuse"],values["plans"]
        print("saved %",round(100*(1-median(b)/median(a)),2),"wins",sum(x>y for x,y in zip(a,b)))
