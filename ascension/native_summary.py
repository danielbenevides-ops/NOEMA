"""Report paired times for GGML and dispatch trials in microseconds."""
import csv
from pathlib import Path
from statistics import median


def read(name):
    with Path(__file__).with_name(name).open() as f:
        return [(p, int(l), int(n), int(r), int(setup), float(err), order,
                 tuple(map(int, times)))
                for p, l, n, r, setup, err, order, *times in csv.reader(f)]


def summarize(rows):
    print("setup median/max", median(r[4] for r in rows), max(r[4] for r in rows))
    print("max error", max(r[5] for r in rows))
    for n in [1, 2, 4, 8, 16, None]:
        times = [r[-1] for r in rows if n is None or n == r[2]]
        print(n, "median us", *map(median, zip(*times)))
        for i in range(len(times[0])-1):
            ratios = [t[i]/t[-1] for t in times]
            print(i, "vs last, wins of last, min/median/max", sum(x>1 for x in ratios),
                  *[round(v, 4) for v in (min(ratios), median(ratios), max(ratios))])


if __name__ == "__main__":
    for path in ("native.csv", "holdout.csv"):
        print(path)
        summarize(read(path))
