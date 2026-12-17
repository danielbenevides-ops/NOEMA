import csv
from pathlib import Path

from metacognition.learn import CAPS, POLICIES, fit, observations
from runtime.batch import TARGETS


def report(path):
    with open(path) as stream:
        rows = list(csv.reader(stream))[1:]
    if len(rows) != 384:
        raise ValueError("incomplete archive")
    print(path, fit(observations(rows[:96])))
    for cap in CAPS:
        for p in POLICIES:
            group = [r for r in rows if r[1:3] == [str(cap), p]]
            hits = sum(int(r[5]) for r in group)
            spent = sum(int(r[4]) for r in group)
            print(cap, p, hits, "per million", round(hits*1e6/spent, 2),
                  "restarts", sum(int(r[3])-1 for r in group),
                  "max ms", round(max(int(r[6]) for r in group)/1e6, 2))


if __name__ == "__main__":
    for task in TARGETS:
        report(Path(__file__).with_name(f"learn_{task}.csv"))
