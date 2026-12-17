"""Read raw per-trial ARM timings and layer-wide overlap statistics."""
import csv
from pathlib import Path
from statistics import median


def summarize(path):
    groups = {}
    stats = {}
    with path.open() as f:
        for row in csv.reader(f):
            if row[0] == 'S':
                stats[row[1]] = list(map(int, row[2:]))
            elif row[0] == 'B':
                key = row[1], int(row[2])
                if len(row) != 12 or sorted(row[7]) != list("0123"):
                    raise ValueError(row)
                groups.setdefault(key, []).append(list(map(int, row[8:])))
            else:
                raise ValueError(row)
    if set(groups) != {(p, l) for p in stats for l in (4, 24)}:
        raise ValueError('missing layer or prompt')
    for key, rows in groups.items():
        if len(rows) != 5:
            raise ValueError(key)
        print(*key, 'median us', *map(median, zip(*rows)), 'worst us', *map(max, zip(*rows)))
    print('transitions', sum((s[0]-1)*36 for s in stats.values()))
    print('whole, partial, matched blocks', *list(map(sum, zip(*stats.values())))[1:])
    misses = [row for (name, _), rows in groups.items() if stats[name][3] == 0 for row in rows]
    for i in (1, 2, 3):
        ratios = [r[i]/r[0] for r in misses]
        print(i, 'miss-only paired time ratio vs full, median/max', median(ratios), max(ratios))


if __name__ == '__main__':
    summarize(Path(__file__).with_name('blocks.csv'))
