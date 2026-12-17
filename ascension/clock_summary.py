"""Replay the search and summarize per-seed scores and paired timings."""
import csv
from pathlib import Path
from statistics import mean, median

LAGS = (3, 5, 7, 9)


def read():
    rows = {}
    with Path(__file__).with_name('clock.csv').open() as f:
        for kind, seed, *rest in csv.reader(f):
            r = rows.setdefault(int(seed), dict(valid={}, paths=[], test=[], times=[]))
            if kind == 'V':
                for item in rest:
                    code, *values = map(int, item.split(':'))
                    r['valid'][code] = values
            elif kind == 'P':
                r['paths'].append(list(map(int, rest)))
            elif kind == 'T':
                index, *values = map(int, rest)
                assert index == len(r['test'])
                r['test'].append(values)
            elif kind == 'B':
                index, *times = map(int, rest)
                assert index == len(r['times'])
                r['times'].append(times)
            else:
                raise ValueError(kind)
    return rows


def accuracy(counts, n):
    return [100*c/(n-d) for c, d in zip(counts, LAGS)]


def replay(r, path):
    base = accuracy(r['valid'][0][1:], 768)
    best = winner = None
    blocked = accepted = 0
    for c in path:
        work, *counts = r['valid'][c]
        acc = accuracy(counts, 768)
        if any(acc[i] < base[i]-1 for i in (0, 1)):
            blocked += 1
            continue
        score = mean(acc[2:])-5*work/2304
        if best is None or score > best:
            accepted += best is not None
            best, winner = score, c
    return winner, blocked, accepted


def summary(data):
    for lower in (1200, 1300):
        rows = [data[s] for s in range(lower, lower+12)]
        print(lower, "policy, accuracy, long, min long, short fails, MAC fraction, median/worst us, paired speed")
        for k in range(len(rows[0]['test'])):
            scores = [accuracy(r['test'][k][2:], 1536) for r in rows]
            longs = [mean(v[2:]) for v in scores]
            failures = sum(any(v[i] < accuracy(r['test'][0][2:], 1536)[i]-1
                               for i in (0, 1)) for v, r in zip(scores, rows))
            timings = [t[k] for r in rows for t in r['times']]
            ratios = [t[0]/t[k] for r in rows for t in r['times']]
            print(k, *(round(mean(v), 3) for v in zip(*scores)),
                  round(mean(longs), 3), round(min(longs), 3), failures,
                  round(mean(r['test'][k][1]/4608 for r in rows), 5),
                  median(timings), max(timings), round(median(ratios), 4))
            if k in (3, 4):
                decisions = [replay(r, r['paths'][k-3]) for r in rows]
                print("genomes, blocked, accepted", [v[0] for v in decisions],
                      sum(v[1] for v in decisions), sum(v[2] for v in decisions))


if __name__ == '__main__':
    summary(read())
