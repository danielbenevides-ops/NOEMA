"""Exact replay detector with a selective rejection option."""
from run import read, gate, mask, percent, TRIALS, LAG
import json, sys, random

WIDTH = 6
MAX_OFFSET = 32


def flags(xs):
    # Only previous occurrences of complete windows are eligible.
    last = {}
    for i in range(len(xs)):
        if i < WIDTH-1:
            yield False
            continue
        window = bytes(xs[i-WIDTH+1:i+1])
        seen = last.get(window)
        yield (seen is not None and i-seen <= MAX_OFFSET
               and len(set(window)) >= 3)
        last[window] = i
        expired = i-MAX_OFFSET
        if expired >= WIDTH-1:
            old = bytes(xs[expired-WIDTH+1:expired+1])
            if last.get(old) == expired:
                del last[old]


def score(files, mode):
    rng = random.Random(1843)
    n = bad = fp = tp = rejected = caught = old = hits = base = 0
    for _ in range(1 if mode == 'clean' else TRIALS):
        for src in files:
            down = mask(len(src),rng) if mode != 'clean' else [False]*len(src)
            rows = []
            for j,(_,y,a,b) in enumerate(src):
                if down[j]:
                    b = src[j-LAG][3]
                    if mode == 'shared':
                        a = src[j-LAG][2]
                rows.append((y,a,b))
            y,a,b = zip(*rows)
            for k,(fall,fa,fb) in enumerate(zip(gate(rows),flags(a),flags(b))):
                n += 1
                bad += down[k]
                fp += fb and not down[k]
                tp += fb and down[k]
                old += (a[k] if fall else b[k]) == y[k]
                base += b[k] == y[k]
                if fa and fb:
                    rejected += 1
                    caught += down[k]
                else:
                    hits += (a[k] if fb else b[k]) == y[k]
    return dict(tpr=percent(tp,bad), fpr=percent(fp,n-bad),
                coverage=percent(n-rejected,n), reject_fault=percent(caught,bad),
                main=percent(base,n), v1=percent(old,n), v2=percent(hits,n),
                selective=percent(hits,n-rejected))


def periodic(length):
    return [[(j,j%length,j%length,j%length) for j in range(800)]]


if __name__ == '__main__':
    files = read(sys.argv[1])
    print(json.dumps({key: {mode:score(src,mode)
                     for mode in ['clean','stale','shared']}
                     for key,src in [('csv',files),('binary',periodic(2)),
                                     ('cycle3',periodic(3))]}))
