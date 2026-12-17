"""Pass runtime and neural checkout roots, respectively."""
import csv
import json
import sys
from pathlib import Path
from time import perf_counter_ns
import numpy as np

runtime, neural = map(Path, sys.argv[1:])
x, y = np.indices((256, 256), dtype=np.uint8)
ops = (np.add, np.bitwise_xor, np.multiply, lambda a,b: b, np.subtract, np.bitwise_and)

def evaluate(key):
    r = [x,y] + list(np.array([0,1,0,0,0,0], dtype=np.uint8))
    for op,d,s in np.frombuffer(bytes.fromhex(key), dtype='u1').reshape(8,3).tolist():
        r[d%8] = ops[op%6](r[d%8], r[s%8])
    return r[0]

policies = ['single','stale8','learned']
for name, target in [('poly', x*y+x+y), ('square',(x+y)**2), ('xor',(x*y)^(x+y))]:
    with (runtime / f'metacognition/learn_{name}.csv').open() as f:
        rows = list(csv.DictReader(f))
    test = {(int(r['cap']),int(r['seed']),r['policy']):r for r in rows if r['policy']!='train'}
    seeds = range(60000,60000+48*128,128)
    if len(test)!=288 or len(rows)!=384:
        raise ValueError(name)
    keys = sorted({r['genome'] for r in test.values()})
    times = []
    for repeat in range(5):
        order = np.random.default_rng(70+repeat).permutation(keys)
        start = perf_counter_ns()
        perfect = {k:int(np.all(evaluate(k)==target)) for k in order}
        times.append(perf_counter_ns()-start)
        for (cap,seed,p),r in test.items():
            if int(r['spent'])>cap or int(r['exact'])!=perfect[r['genome']]:
                raise ValueError((name,seed,p))
    print(name, len(keys), 'distinct finalists, perfect',sum(perfect.values()),'audit ns',times)
    for cap in [3712,10880]:
        scores = np.array([[int(test[cap,s,p]['exact']) for p in policies] for s in seeds])
        diff = scores[:,2]-scores[:,1]
        print(cap,scores.sum(0),'learned vs stale8 wins/losses',sum(diff>0),sum(diff<0))

rows = list(map(json.loads,(neural/'ascension/transfer.jsonl').read_text().splitlines()))
if sorted(r['seed'] for r in rows)!=list(range(400,420)):
    raise ValueError('seeds')
def scores(p):
    return 100*np.array([r['runs'][p]['test'] for r in rows])/np.array([2045,2043,2041,2039,2045])
idx = np.random.default_rng(447).integers(20,size=(20000,20))
for p in ('fixed','random'):
    delta = scores('joint')-scores(p)
    print('joint minus',p,'per task pp',delta.mean(0).round(3))
    for cols in ([0,1,3,4],[0,1,3],[3]):
        gap = delta[:,cols].mean(1)
        print(cols,round(gap.mean(),3),np.quantile(gap[idx].mean(1),[.025,.975]).round(3))
