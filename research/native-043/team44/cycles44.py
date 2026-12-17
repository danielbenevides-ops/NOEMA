"""Equal labels and prefixes. Each method runs independently, after common inference."""
import json, sys, time, random
from collections import Counter, defaultdict
from pathlib import Path
here = Path(__file__).resolve().parent
sys.path.insert(0, str(Path.cwd()))
from adapt43 import specialists, recall
from online42 import memory, add
from meta41 import read, choose

def run(method, cycle, votes):
    start = time.process_time()
    tic = time.perf_counter()
    folder = here/'private'
    w = json.loads(Path('lab41/frozen.json').read_text())['weights']
    compact = method in ('warm','cold','reset','fixed')
    online = method in ('online42','adaptive')
    dense = method in ('suffix','adaptive')
    a,b = defaultdict(Counter),defaultdict(Counter)
    if not compact:
        for f in sorted({row[0] for row in read(Path('lab41/fit.csv'))}):
            data = Path(f).read_bytes()
            for i in range(len(data)):
                if online: add(a,data,i)
                if dense: recall(b,data,i)
    scores = {}
    for family in ('grid','stack','events'):
        if method == 'cold' or not compact: votes = defaultdict(Counter)
        bank,ext = a.copy(),b.copy()
        hits = n = pos = 0
        data = (folder/f'{family}.{cycle}').read_bytes()
        for file,i,y,p,q,s,t in read(folder/f'{family}-{cycle}'/'transfer.csv'):
            assert Path(file).resolve() == folder/f'{family}.{cycle}' and 64 <= i and pos <= i
            base = choose(w,p,q,s,t)
            while pos < i:
                for seed,table,lengths in ((a,bank,(3,5,8,13,21,34,55) if online else ()),
                    (b,ext,range(2,19) if dense else ((2,3,5,8,13) if compact else ()))):
                    for k in lengths:
                        if k > pos: break
                        key = data[pos-k:pos]
                        if key in seed and table[key] is seed[key]:
                            table[key] = seed[key].copy()
                        table[key][data[pos]] += 1
                pos += 1
            if online: old = memory(bank,data,i,base)
            if method == 'online42': pred = old
            else:
                top,k,conf,support = specialists(ext,data,i,base)
                if method in ('suffix','fixed'): pred = top
                else:
                    ctx = (k>=5,k>=8,conf>=.7,support>=2)
                    candidates = (old,base,top) if not compact else (base,top)
                    bias = ([1] if not compact else [])+[1.5 if k<5 else 0,3 if k>=5 else 0]
                    v = votes[ctx]
                    pick = max(range(len(candidates)), key=lambda j:v[j]+bias[j])
                    pred = candidates[pick]
                    for j,c in enumerate(candidates): v[j] += int(c==y)-int(base==y)
            assert data[i] == y
            hits += pred == y
            n += 1
        assert n == 160
        scores[family] = hits
    return dict(cycle=cycle, method=method, hits=sum(scores.values()), by_family=scores,
                n=480, cpu_ms=round(1000*(time.process_time()-start),3),
                wall_ms=round(1000*(time.perf_counter()-tic),3))

if __name__ == '__main__':
    state = defaultdict(Counter)
    rows = []
    for cycle in range(4):
        order = ['online42','suffix','adaptive','cold','warm']
        random.Random(654+cycle).shuffle(order)
        for method in order:
            rows.append(run(method,cycle,state))
    print(json.dumps(rows))
