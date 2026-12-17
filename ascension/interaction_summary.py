"""Aggregate held-out accuracy and raw ARM feature encoding times."""
import csv
from collections import defaultdict
from pathlib import Path
from statistics import mean, median


def records(name):
    with Path(__file__).with_name(name).open() as f:
        yield from csv.reader(f)


def report(groups):
    for key, rows in sorted(groups.items()):
        print(key, len(rows), *(round(mean(col)/15.36, 2) for col in zip(*rows)))


if __name__ == "__main__":
    groups = defaultdict(list)
    times = []
    for tag, seed, arg, *values in records('hybrid.csv'):
        if int(seed) < 1500:
            continue
        if tag == 'B':
            times.append(list(map(int,values)))
        else:
            groups[tag+arg].append(list(map(int,values)))
    report(groups)
    print('ARM median ns', *map(median, zip(*times)))
    groups.clear()
    fits, encode = [], []
    for row in records('learn.csv'):
        seed, shift, d, cost, *tail = map(int,row)
        fits.append(cost)
        encode.extend(tail[:5])
        groups[d].append(tail[5:])
    report(groups)
    for key, values in [('fit',fits),('encode',encode)]:
        print(key,'median/max ns',median(values),max(values))
