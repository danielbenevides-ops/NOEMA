"""Replay source-specific stopping rules using paired forced outcomes."""
from metacognition.timing_policy import TARGETS, HELD_OUT, STEPS, groups, fit


def replay(g, rule):
    for t in STEPS:
        key = g["0"][f"g{t}"]
        if key in rule:
            return g[str(t) if rule[key] else "-1"]
    return g["0"]


def summarize():
    for task in TARGETS:
        samples = groups(task)
        rule = fit(samples)
        print(task,rule,"training hits",sum(int(replay(g,rule)["hit"]) for g in samples))
        for target in HELD_OUT:
            outcomes = [replay(g,rule) for g in groups(target)]
            print(target,sum(int(r["hit"]) for r in outcomes),
                  "early",sum(int(r["first"]) in (2,4) for r in outcomes))


if __name__ == "__main__":
    summarize()
