"""Compare paired elapsed times on the same prompt, layer and round."""
import csv
from pathlib import Path
from statistics import median


def read():
    rows = []
    with Path(__file__).with_name('adaptive.csv').open() as f:
        for label, layer, n, hits, skips, trial, order, *times in csv.reader(f):
            rows.append((label, int(layer), int(n), int(hits), int(skips),
                         int(trial), order, tuple(map(int, times))))
    return rows


def summary(rows):
    for label, layer in sorted(set(r[:2] for r in rows)):
        group = [r for r in rows if r[:2] == (label, layer)]
        print(*group[0][:5], *map(median, zip(*(r[-1] for r in group))))
    for title, group in [('all', rows), ('hit', [r for r in rows if r[4]]),
                         ('miss', [r for r in rows if not r[4]])]:
        if not group:
            continue
        for a, b in [(0, 2), (0, 3), (1, 3), (2, 3)]:
            ratios = [r[-1][a]/r[-1][b] for r in group]
            print(title, a, b, len(group), sum(v>1 for v in ratios),
                  *[round(v, 5) for v in (min(ratios), median(ratios), max(ratios))])


if __name__ == '__main__':
    summary(read())
