import csv
from collections import Counter
from pathlib import Path
from metacognition.transfer import CAPS, TARGETS


def report():
    names = ("single","stale8","local","pool","guard")
    totals = Counter()
    for task in TARGETS:
        with Path(__file__).with_name(f"transfer_{task}.csv").open() as f:
            rows = list(csv.DictReader(f))
        keyed = {(int(r["seed"]),int(r["cap"]),r["policy"]):r for r in rows}
        if len(rows) != 240 or len(keyed) != 240:
            raise ValueError("invalid pairing")
        for cap in CAPS:
            hits = Counter()
            for i in range(24):
                for p in names:
                    r = keyed[150000+128*i,cap,p]
                    if int(r["spent"]) > cap:
                        raise ValueError("over budget")
                    hits[p] += int(r["exact"])
                    if p == "guard":
                        totals.update({k:int(r[k]) for k in ("accept","sparse","conflict","unstable","changed")})
            print(task,cap,dict(hits))
            totals.update(hits)
        print("worst ms",max(int(r["ns"]) for r in rows)/1e6)
    print(totals)


if __name__ == "__main__":
    report()
