"""Delayed confidence evaluation. CSV rows are processed in input order."""
import csv, json, math, sys
from collections import defaultdict, deque

DELAY = 16
NAMES = ('half', 'prior', 'hist', 'adaptive')

def evaluate(rows, trace=None):
    prior = [1, 2]
    hist = defaultdict(lambda: [0, 0])
    recent = deque()
    counts = defaultdict(lambda: [0, 0])
    losses = [0.] * 3
    pending = deque()
    files = {}
    all_scores = [0.] * 6
    last = {}

    def reveal():
        name, row, bucket, pair, parts, probs = pending.popleft()
        y = int(row['y'])
        if not 0 <= y < 256:
            raise ValueError('invalid target')
        ok = int(y == int(row['p64']))
        for a in (files[name], all_scores):
            a[0] += 1
            a[1] += ok
            for j, p in enumerate(probs, 2):
                a[j] += (p-ok)**2
        for a in (prior, hist[bucket], counts[bucket], counts[pair]):
            a[0] += ok
            a[1] += 1
        recent.append((bucket, pair, ok))
        if len(recent) > 192:
            b, k, z = recent.popleft()
            for a in (counts[b], counts[k]):
                a[0] -= z
                a[1] -= 1
        for j, p in enumerate(parts):
            losses[j] = .99*losses[j] + (ok-p)**2

    for row in rows:
        if len(pending) == DELAY:
            reveal()
        name, pos = row['file'], int(row['i'])
        if pos <= last.get(name, -1):
            raise ValueError('positions must increase per file')
        last[name] = pos
        files.setdefault(name, [0.] * 6)
        m = float(row['m64'])
        if not math.isfinite(m) or m < 0:
            raise ValueError('invalid margin')
        b = max(-8, min(5, math.frexp(m)[1])) if m else -9
        pair = (b, int(row['p64']) == int(row['p32']))
        base = prior[0]/prior[1]
        def estimate(a, center):
            return (a[0]+6*center)/(a[1]+6)
        long = estimate(hist[b], base)
        parts = (long, estimate(counts[b], long), estimate(counts[pair], long))
        w = [math.exp(-2*(v-min(losses))) for v in losses]
        mixture = sum(p*v for p,v in zip(parts,w))/sum(w)
        probs = (.5, base, long, mixture)
        if trace is not None:
            trace.append(probs)
        pending.append((name, row, b, pair, parts, probs))
    while pending:
        reveal()
    if not files:
        raise ValueError('empty data')

    def summary(a):
        return [int(a[0]), *[round(x/a[0], 7) for x in a[1:]]]
    return dict(delay=DELAY, columns=['n', 'acc', *NAMES],
                total=summary(all_scores), files=[summary(v) for v in files.values()])

def test():
    import random
    rng = random.Random(10904)
    rows = []
    for f in range(3):
        for i in range(512):
            m = rng.choice([.04, .25, 1.])
            ok = rng.random() < (.1 + .7*(m>.1) if f!=1 else .2)
            rows.append(dict(file=str(f), i=i, p32=0, p64=1, m32=0, m64=m, y=int(ok)))
    a,b = [],[]
    result = evaluate(iter(rows), a)
    for r in rows[511:]:
        r['y'] ^= 1
    evaluate(iter(rows), b)
    assert a[:511+DELAY] == b[:511+DELAY] and a[511+DELAY] != b[511+DELAY]
    assert result['total'][0] == 1536 and result['total'][2] == .25
    return result

if __name__ == '__main__':
    if sys.argv[1] == '--test':
        print(json.dumps(test()))
    else:
        with open(sys.argv[1], newline='') as f:
            print(json.dumps(evaluate(csv.DictReader(f))))
