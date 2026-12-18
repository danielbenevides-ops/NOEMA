"""Frozen prequential readout; no labels are used in the evaluation suffix."""
import csv, json, math, random, statistics, sys
from collections import defaultdict

B = 16
R = 24


def streams(path):
    rows = defaultdict(dict)
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            key, i = row["file"], int(row["i"])
            a, b, y = (int(row[k]) for k in ("p32", "p64", "y"))
            u, v = float(row["m32"]), float(row["m64"])
            if i in rows[key] or not all(0 <= x <= 255 for x in (a, b, y)):
                raise ValueError("Invalid byte or duplicate position")
            if not math.isfinite(u) or not math.isfinite(v):
                raise ValueError("Invalid margin")
            rows[key][i] = (a, b, u, v, y)
    return [[g[i] for i in sorted(g)] for _, g in sorted(rows.items())]


def experiment(rows):
    cut = len(rows) // 2
    stop = cut + ((len(rows)-cut)//B)*B
    if cut < B:
        raise ValueError("Each file needs at least 32 observations")
    train = rows[:cut]
    def threshold(k):
        values = [x[k] for x in train]
        med = statistics.median_low(values)
        if med == max(values):
            return max((x for x in values if x < med), default=med)
        return med

    ma, mb = threshold(2), threshold(3)
    table = defaultdict(lambda: [0, 0, 0])

    def keys(i, j):
        _, b, _, v, _ = rows[i]
        a, _, u, _, _ = rows[j]
        return (v > mb,), (v > mb, a == b, u > ma)

    for i, (a, b, _, _, y) in enumerate(train):
        for key in keys(i, i):
            t = table[key]
            t[0] += b == y
            t[1] += a == y
            t[2] += 1

    def score(mode):
        rng = random.Random(mode)
        hits = error = switches = 0
        for start in range(cut, stop, B):
            order = list(range(start-B, start))
            if mode >= 0:
                rng.shuffle(order)
            for i, j in enumerate(order, start):
                small, full = keys(i, i if mode == -3 else j)
                n, m, z = table[small]
                p, q = (n+1)/(z+2), (m+1)/(z+2)
                if mode != -2:
                    n, m, z = table[full]
                    p, q = (n+8*p)/(z+8), (m+8*q)/(z+8)
                action = int(q > p)
                a, b, _, _, y = rows[i]
                hits += (b, a)[action] == y
                switches += action
                error += (p - (b == y))**2
        return hits, error, switches
    return stop-cut, sum(x[1] == x[4] for x in rows[cut:stop]), {
        m: score(m) for m in range(-3, R)}


def evaluate(files):
    runs = [experiment(f) for f in files]
    n = sum(x[0] for x in runs)
    if not n:
        raise ValueError("Empty stream")
    result = dict(files=len(files), n=n, fixed64=sum(x[1] for x in runs))
    for name, modes in (("live", [-3]), ("off", [-2]), ("lag16", [-1]),
                        ("lag16_perm_mean", range(R))):
        totals = [sum(d[m][k] for _, _, d in runs for m in modes)/len(modes)
                  for k in range(3)]
        result[name] = dict(hits=round(totals[0], 3), brier64=round(totals[1]/n, 6),
                            route32=round(totals[2], 3))
    result["worst_live_off_pp"] = round(min(
        100*(d[-3][0]-d[-2][0])/size for size, _, d in runs), 4)
    return result


if __name__ == "__main__":
    print(json.dumps(evaluate(streams(sys.argv[1])), allow_nan=False))
