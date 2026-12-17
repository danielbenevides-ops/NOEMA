"""Recompute aggregate and paired results from cycle 2 CSVs."""
import csv
from pathlib import Path
from statistics import mean, median

ROOT = Path(__file__).parent


def groups(filename, case=None):
    data = {}
    with (ROOT / filename).open() as stream:
        for row in csv.DictReader(stream):
            if row.get("case") != case:
                continue
            group = data.setdefault(row["policy"], {})
            if row["seed"] in group:
                raise ValueError("duplicate seed")
            group[row["seed"]] = row
    if len(data["window"]) != 64 or any(g.keys() != data["window"].keys() for g in data.values()):
        raise ValueError("unpaired trials")
    return data


def report():
    for case in ("stable", "change", None):
        data = groups("costs.csv", case) if case else groups("live.csv")
        key = "hits" if case else "heldout"
        print(case or "Genesis", key, "mean min W/T/L worst(window-policy)")
        for name, group in sorted(data.items()):
            scores = [int(r[key]) for r in group.values()]
            delta = [int(data["window"][s][key]) - int(r[key]) for s, r in group.items()]
            print(name, round(mean(scores), 3), min(scores),
                  sum(d > 0 for d in delta), delta.count(0), sum(d < 0 for d in delta), min(delta))
            if not case:
                rows = group.values()
                print("  perfect, train perfect, mean mutations, mean gains, median/max ms:",
                      scores.count(256), sum(r["final"] == "512" for r in rows),
                      mean(int(r["mutations"]) for r in rows), mean(int(r["gains"]) for r in rows),
                      median(int(r["wall_ns"]) for r in rows)/1e6, max(int(r["wall_ns"]) for r in rows)/1e6)


if __name__ == "__main__":
    report()
