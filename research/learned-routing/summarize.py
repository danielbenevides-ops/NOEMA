import csv
from collections import defaultdict
from statistics import mean, stdev

groups = defaultdict(dict)
with open("raw.csv") as f:
    reader = csv.reader(f)
    header = next(reader)
    for row in reader:
        family, noise, period, seed, *hits = map(int, row)
        group = groups[family, noise, period]
        assert seed not in group and len(hits) == 8
        assert all(0 <= h <= 5500 for h in hits)
        group[seed] = hits

seeds = range(51000, 51300)
assert len(groups) == 39
for group in groups.values():
    assert set(group) == set(seeds)

def report(keys, name):
    # Cluster by seed across conditions to preserve paired dependencies.
    scores = [[mean(groups[k][s][m] for k in keys)/55 for s in seeds] for m in range(8)]
    rates = list(map(mean, scores))
    delta = [x-y for x,y in zip(scores[6], scores[3])]
    d = mean(delta)
    half = 1.968 * stdev(delta) / len(delta)**0.5
    local = [x-y for x,y in zip(scores[6], scores[4])]
    dl = mean(local)
    hl = 1.968 * stdev(local) / len(local)**0.5
    print(name, *(f"{x:.4f}" for x in rates+[d, d-half, d+half, dl, dl-hl, dl+hl]), sep=",")

print("set", *header[4:], "vs_adaptive_pp", "lo95", "hi95", "vs_local_pp", "local_lo95", "local_hi95", sep=",")
for k in sorted(groups):
    report([k], "-".join(map(str,k)))
for family in range(5):
    report([k for k in groups if k[0] == family], f"family{family}")
report([k for k in groups if k[0] < 3], "familiar")
report([k for k in groups if k[0] >= 3], "unseen")
