"""Aggregate elapsed time and successes before taking their ratio."""
import csv
import sys
from collections import defaultdict
from statistics import median


def rate(rows):
    return 1e9 * sum(int(r["exact"]) for r in rows) / sum(
        int(r["elapsed_ns"]) + int(r["overhead_ns"]) for r in rows)


def report(path):
    by_policy = defaultdict(list)
    with open(path) as stream:
        for r in csv.DictReader(stream):
            by_policy[r["policy"]].append(r)
    for policy, rows in sorted(by_policy.items()):
        reps = sorted({r["repeat"] for r in rows})
        times = [int(r["elapsed_ns"]) / 1e6 for r in rows]
        print(policy, len(rows), sum(int(r["exact"]) for r in rows),
              round(rate(rows), 3), "median/max ms", round(median(times), 2), round(max(times), 2),
              "per repeat", [round(rate([r for r in rows if r["repeat"] == rep]), 2)
                             for rep in reps])


if __name__ == "__main__":
    for path in sys.argv[1:]:
        report(path)
