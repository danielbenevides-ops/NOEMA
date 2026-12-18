"""Isolated prequential replay of silent stale predictions."""
import csv
import json
import random
import sys
from collections import defaultdict, deque

BLOCK, LAG, WINDOW, DELAY, THRESHOLD = 96, 17, 32, 8, 5
TRIALS = 16


def read(path):
    data = defaultdict(list)
    with open(path, newline='') as stream:
        for row in csv.DictReader(stream):
            i, y, a, b = (int(row[k]) for k in ('i', 'y', 'p32', 'p64'))
            if not all(0 <= x < 256 for x in (y, a, b)):
                raise ValueError('expected bytes')
            data[row['file']].append((i, y, a, b))
    for rows in data.values():
        rows.sort()
        if len({r[0] for r in rows}) != len(rows):
            raise ValueError('duplicate position')
    if not data:
        raise ValueError('empty stream')
    return [data[name] for name in sorted(data)]


def gate(rows):
    pending, observed = deque(), deque()
    for y, backup, main in rows:
        if len(pending) == DELAY:
            target, a, b = pending.popleft()
            observed.append(int(a == target) - int(b == target))
            if len(observed) > WINDOW:
                observed.popleft()
        yield sum(observed) >= THRESHOLD
        pending.append((y, backup, main))


def mask(n, rng):
    # One stale block in each complete pair. Leave all remaining rows clean.
    blocks = [False] * n
    for start in range(WINDOW, n - 2 * BLOCK + 1, 2 * BLOCK):
        k = start + rng.randrange(2) * BLOCK
        blocks[k:k+BLOCK] = [True] * BLOCK
    return blocks


def percent(a, n):
    return round(100 * a / n, 3) if n else None


def evaluate(files, mode):
    rng, control = random.Random(1843), random.Random(501)
    total = bad = main = reserve = hit = fp = tp = scrambled = 0
    for _ in range(1 if mode == 'clean' else TRIALS):
        for src in files:
            n = len(src)
            down = mask(n, rng) if mode != 'clean' else [False] * n
            rows = []
            for j, (_, y, a, b) in enumerate(src):
                if down[j]:
                    b = src[j-LAG][3]
                    if mode == 'shared':
                        a = src[j-LAG][2]
                rows.append((y, a, b))
            flags = list(gate(rows))
            shift = control.randrange(1, n) if n > 1 else 0
            for j, (y, a, b) in enumerate(rows):
                total += 1
                bad += down[j]
                tp += flags[j] and down[j]
                fp += flags[j] and not down[j]
                main += b == y
                reserve += a == y
                hit += (a if flags[j] else b) == y
                scrambled += (a if flags[j-shift] else b) == y
    return dict(fault_pct=percent(bad,total), tpr=percent(tp,bad),
                fpr=percent(fp,total-bad), main=percent(main,total),
                backup=percent(reserve,total), gated=percent(hit,total),
                shifted=percent(scrambled,total), gain_pp=percent(hit-main,total))


if __name__ == '__main__':
    files = read(sys.argv[1])
    print(json.dumps(dict(files=len(files), n=sum(map(len, files)), trials=TRIALS,
                          **{k: evaluate(files,k) for k in ['clean','stale','shared']})))
