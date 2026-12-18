"""Bounded online selection from precomputed native predictions."""
import csv
import json
import math
import sys
import time
from collections import OrderedDict

LIMIT = 256
MODES = ('p64', 'cold', 'frozen', 'restart', 'carry')


def read(path):
    files = {}
    with open(path, newline='') as handle:
        for row in csv.DictReader(handle):
            i, y, a, b = (int(row[k]) for k in ('i', 'y', 'p32', 'p64'))
            s, t = (float(row[k]) for k in ('m32', 'm64'))
            if i < 0 or not all(0 <= v <= 255 for v in (y, a, b)):
                raise ValueError('invalid index or byte')
            if not math.isfinite(s) or not math.isfinite(t):
                raise ValueError('nonfinite margin')
            rows = files.setdefault(row['file'], {})
            if i in rows:
                raise ValueError('duplicate position')
            rows[i] = a, b, s > t, y
    return {name: [rows[i] for i in sorted(rows)] for name, rows in sorted(files.items())}


def score(rows, bank, learn):
    hits = 0
    for a, b, confident, y in rows:
        key = a, b, confident
        value = bank.get(key, 0)
        prediction = a if value > 0 else b
        hits += prediction == y
        if learn and a != b:
            if key not in bank and len(bank) == LIMIT:
                bank.popitem(last=False)
            bank[key] = min(8, max(-8, value + (a == y) - (b == y)))
            bank.move_to_end(key)
    return hits


def main(fit_path, test_path):
    start = time.process_time()
    fit, test = read(fit_path), read(test_path)
    if not fit or len(test) < 2 or fit.keys() & test.keys():
        raise ValueError('need disjoint files and at least two test files')
    prior = OrderedDict()
    for rows in fit.values():
        score(rows, prior, True)
    result = dict(modes=MODES, limit=LIMIT, prior_size=len(prior), files=len(test),
                  n=sum(map(len, test.values())), hits={})
    groups = list(test.values())
    for mode in MODES:
        def run(rows, state):
            if mode == 'p64':
                return score(rows, {}, False)
            if mode == 'frozen':
                return score(rows, prior, False)
            if mode == 'restart':
                return score(rows, prior.copy(), True)
            if mode == 'cold':
                return score(rows, OrderedDict(), True)
            return score(rows, state, True)

        def record(stage, hits):
            result['hits'].setdefault(stage, []).append(hits)

        for stage, order in [('novel', groups), ('reverse', groups[::-1])]:
            state = prior.copy()
            record(stage, sum(run(rows, state) for rows in order))

        sums = [0] * 4
        for i, a in enumerate(groups):
            b = groups[(i + 1) % len(groups)]
            state = prior.copy()
            sums[0] += run(a, state)
            sums[1] += run(a, state.copy())
            sums[2] += run(b, state)
            sums[3] += run(a, state)
        for stage, hits in zip(('A', 'AA', 'AB', 'ABA'), sums):
            record(stage, hits)
    result['cpu_ms'] = round(1000 * (time.process_time() - start), 2)
    print(json.dumps(result, separators=(',', ':')))


if __name__ == '__main__':
    main(*sys.argv[1:])
