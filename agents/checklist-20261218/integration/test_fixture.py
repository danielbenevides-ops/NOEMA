import csv, random, tempfile
from run import evaluate, streams

g = random.Random(502)
data = []
for i in range(2048):
    u = g.randrange(2)
    data.append(["example", i, 1-u, 0, 1, u, 0])
with tempfile.NamedTemporaryFile("w+", newline="") as f:
    out = csv.writer(f)
    out.writerow("file i y p32 p64 m32 m64".split())
    out.writerows(reversed(data))
    f.flush()
    files = streams(f.name)
result = evaluate(files)
assert result["live"]["hits"] == 1024
for mode in ("off", "lag16", "lag16_perm_mean"):
    assert 420 < result[mode]["hits"] < 600
    assert result[mode]["brier64"] > result["live"]["brier64"]
for i in range(1024, 2048):
    a, b, u, v, y = files[0][i]
    files[0][i] = (a, b, u, v, 1-y)
flipped = evaluate(files)
for mode in ("live", "off", "lag16", "lag16_perm_mean"):
    assert result[mode]["route32"] == flipped[mode]["route32"]
    assert result[mode]["hits"]+flipped[mode]["hits"] == 1024
print(result)
