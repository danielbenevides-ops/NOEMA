"""Run beside trials.csv and bounded.csv with Python 3."""
import csv
from pathlib import Path
from statistics import median

for filename in ("trials.csv", "bounded.csv"):
    with Path(__file__).with_name(filename).open() as f:
        rows = [list(map(int, row)) for row in list(csv.reader(f))[1:]]
    assert len(rows) == 180
    print(filename, "n mode table reset forward best Q1_best Q3_best wins_best")
    for n in (160, 4096, 262144):
        for mode in range(4):
            group = [r for r in rows if r[:2] == [n, mode]]
            assert sorted(r[2] for r in group) == list(range(15))
            assert all(len(r)==9 and min(r[4:8])>0 for r in group)
            ratios = [median(r[i]/r[6] for r in group) for i in (4,5,7)]
            best = sorted(min(r[4],r[5],r[7])/r[6] for r in group)
            print(n, mode, *(f"{x:.2f}" for x in ratios+[best[7],best[3],best[11]]),
                  sum(x>1 for x in best))
