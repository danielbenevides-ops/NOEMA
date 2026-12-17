"""Fresh streams. Hold the memory algorithm constant, vary only reward retention."""
from collections import Counter, defaultdict
import sys, json, random, time
from pathlib import Path
import prepare44 as prep
import cycles44 as bench

def main():
    root = prep.HERE/'replica'
    root.mkdir(mode=0o700, exist_ok=False)
    prep.HERE = bench.here = root
    original = prep.sample
    prep.sample = lambda family, cycle: original(family, cycle+100)
    with (root/'manifest.json').open('w') as log:
        from contextlib import redirect_stdout
        with redirect_stdout(log):
            prep.main()
    modes = ['cold','reset','warm','fixed']
    results = []
    for offset in range(4):
        state = defaultdict(Counter)
        for i in range(4):
            cycle = (i+offset)%4
            order = modes.copy()
            random.Random(421+offset*4+i).shuffle(order)
            for name in order:
                data = state if name == 'warm' else defaultdict(Counter)
                rec = bench.run(name,cycle,data)
                rec.update(offset=offset, step=i)
                results.append(rec)
    print(json.dumps(results))

if __name__ == '__main__':
    main()
