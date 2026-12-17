"""Stress test. Within each stream switch grammar twice at irregular boundaries."""
from collections import defaultdict, Counter
from pathlib import Path
from contextlib import redirect_stdout
import random, json, time
import prepare44 as prep
import cycles44 as bench

families = ['grid','stack','events']
original = prep.sample
def shifted(family, cycle):
    j = families.index(family)
    rng = random.Random(561000 + 3*cycle+j)
    left, right = rng.randrange(140,260), rng.randrange(420,565)
    bounds = [0,left,right,704]
    return ''.join(original(families[(j+i)%3],300+9*cycle+3*j+i)[:bounds[i+1]-bounds[i]]
                   for i in range(3))

if __name__ == '__main__':
    root = prep.HERE/'shift'
    root.mkdir(mode=0o700, exist_ok=False)
    prep.HERE = bench.here = root
    prep.sample = shifted
    with (root/'manifest.json').open('w') as log, redirect_stdout(log):
        prep.main()
    results = []
    for offset in range(4):
        state = defaultdict(Counter)
        for i in range(4):
            cycle = (i+offset)%4
            order = ['fixed','warm','cold','reset']
            random.Random(7741+offset*4+i).shuffle(order)
            for name in order:
                votes = state if name == 'warm' else defaultdict(Counter)
                rec = bench.run(name,cycle,votes)
                rec.update(offset=offset,step=i)
                results.append(rec)
    print(json.dumps(dict(manifest=json.loads((root/'manifest.json').read_text()),rows=results)))
