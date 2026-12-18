"""Online label budget for NOEMA. Only the scorer and queried updates see y."""
import csv
import json
import math
import random
import statistics
import sys

REPS = 16
MODES = ('stride', 'first_diff', 'uniform', 'active')


def load(path):
    streams = {}
    with open(path, newline='') as fp:
        for r in csv.DictReader(fp):
            name = r['file']
            i, a, b, y = (int(r[k]) for k in ('i', 'p32', 'p64', 'y'))
            s, t = float(r['m32']), float(r['m64'])
            if not (all(0 <= x < 256 for x in (a, b, y)) and
                    all(math.isfinite(x) and x >= 0 for x in (s, t))):
                raise ValueError('invalid byte or margin')
            stream = streams.setdefault(name, {})
            if i in stream:
                raise ValueError('duplicate position')
            key = (s > t, min(s,t) > 0.5 * max(s,t), a in b' \t\r\n', b in b' \t\r\n')
            stream[i] = (a, b, key, y)
    if not streams:
        raise ValueError('empty CSV')
    return [[stream[k] for k in sorted(stream)] for stream in streams.values()]


def trial(rows, mode, seed):
    rng = random.Random(seed)
    n = len(rows)
    left = n // 4
    slots = set(rng.sample(range(n), left)) if mode == 'uniform' else ()
    table = {}
    diff = hits = queried_diff = 0
    for i, (a, b, key, y) in enumerate(rows):
        # votes = [number of queries, exclusive wins for a, exclusive wins for b]
        votes = table.setdefault(key, [0, 0, 0])
        q, u, v = votes
        pred = a if u > v else b
        diff += (a != b)
        remaining = n - i
        if mode == 'uniform':
            ask = i in slots
        elif mode == 'stride':
            ask = i % 4 == 3
        else:
            ask = a != b and left > 0
            if ask and mode == 'active':
                rate = (diff + 1) / (i + 4)
                need = left / max(1, remaining * rate)
                # Favour unfamiliar contexts and predictors without a clear lead.
                value = 0.4 + 1 / math.sqrt(1 + q) + 0.5 / (1 + abs(u - v))
                ask = need >= 1 or rng.random() < need * value
            if left == remaining:
                ask = True
        # No access to y in decision logic. hits does not feed back.
        hits += pred == y
        if ask:
            left -= 1
            if a != b:
                queried_diff += 1
                votes[0] += 1
                votes[1] += a == y
                votes[2] += b == y
    assert left == 0
    if mode == 'first_diff':
        assert queried_diff == min(diff, n // 4)
    return hits, queried_diff


def main(path):
    streams = load(path)
    rows = [r for s in streams for r in s]
    n = len(rows)
    out = dict(files=len(streams), n=n, labels=sum(len(s)//4 for s in streams),
               disagreements=sum(a != b for a,b,_,y in rows),
               p32=sum(a == y for a,b,_,y in rows),
               p64=sum(b == y for a,b,_,y in rows),
               larger_margin=sum((a if k[0] else b)==y for a,b,k,y in rows))
    totals = {}
    for mode in MODES:
        reps = REPS if mode in ('uniform','active') else 1
        runs = []
        for rep in range(reps):
            runs.append([trial(s, mode, 480000 + rep*10000 + j)
                         for j,s in enumerate(streams)])
        totals[mode] = [statistics.mean(v[0] for v in col) for col in zip(*runs)]
        hits = sum(totals[mode])
        out[mode] = dict(hits=round(hits,3), pct=round(hits*100/n,4),
                         queried_diff=round(statistics.mean(sum(q for _,q in rs)
                                                            for rs in runs),3))
    out['active_minus_first_diff_pp_by_file'] = [
        round(100*(x-y)/len(s),4) for x,y,s in
        zip(totals['active'], totals['first_diff'], streams)]
    print(json.dumps(out, separators=(',', ':')))


if __name__ == '__main__':
    main(sys.argv[1])
