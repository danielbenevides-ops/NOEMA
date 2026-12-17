import csv
import sys
import statistics as st
from collections import defaultdict

groups = defaultdict(dict)
with open("raw.csv") as f:
    rows = csv.reader(f)
    assert next(rows) == "family noise period seed mode hits slot_steps".split()
    for row in rows:
        family, noise, period, seed, mode, hits, slots = map(int, row)
        key = family, noise, period
        assert (seed, mode) not in groups[key]
        assert 0 <= hits <= 5500 and 0 <= slots <= 88000
        groups[key][seed, mode] = hits, slots

assert len(groups) == 27
print("family,noise,period,grow,prune,random,adaptive,slots_g,slots_p,slots_r,slots_a,best_control,delta_pp,lo95,hi95")
for key, values in sorted(groups.items()):
    assert len(values) == 1200
    seeds = range(int(sys.argv[1]), int(sys.argv[1])+300)
    scores = [[values[s, m][0]/55 for s in seeds] for m in range(4)]
    means = list(map(st.mean, scores))
    slots = [st.mean(values[s, m][1]/5500 for s in seeds) for m in range(4)]
    best = max(range(3), key=means.__getitem__)
    diff = [a-b for a,b in zip(scores[3], scores[best])]
    d = st.mean(diff)
    margin = 1.968*st.stdev(diff)/len(diff)**0.5
    print(*key, *(f"{x:.4f}" for x in means+slots), best,
          *(f"{x:.4f}" for x in (d,d-margin,d+margin)), sep=",")
