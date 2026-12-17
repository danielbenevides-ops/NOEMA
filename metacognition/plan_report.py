import csv
from pathlib import Path

from metacognition.horizon import CAPS, POLICIES, training
from runtime.batch import TARGETS


def report():
    data = []
    cost = 0
    for task in TARGETS:
        cost += sum(int(r[4]) for r in training(task))
        with Path(__file__).with_name(f"plan_{task}.csv").open() as stream:
            rows = list(csv.DictReader(stream))
        expected = {(80000+128*i, c, p) for i in range(48) for c in CAPS
                    for p in (*POLICIES, "horizon")}
        if len(rows) != len(expected) or expected != {
                (int(r["seed"]), int(r["cap"]), r["policy"]) for r in rows}:
            raise ValueError("incomplete pairing")
        data.extend(rows)
        for cap in CAPS:
            for p in (*POLICIES, "horizon"):
                group = [r for r in rows if int(r["cap"]) == cap and r["policy"] == p]
                print(task, cap, p, sum(int(r["exact"]) for r in group),
                      sum(int(r["starts"])-1 for r in group))
    for p in (*POLICIES, "horizon"):
        group = [r for r in data if r["policy"] == p]
        hits = sum(int(r["exact"]) for r in group)
        spent = sum(int(r["spent"]) for r in group)
        extra = cost if p in ("learned", "horizon") else 0
        print(p, hits, spent, hits*1e6/spent, hits*1e6/(spent+extra),
              max(int(r["ns"]) for r in group)/1e6)


if __name__ == "__main__":
    report()
