"""Random change points and cost-normalized feedback."""
import csv
import random
import sys
from math import log, sqrt

from runtime.budget import schedule

COSTS = (1, 2, 3, 4)
BUDGET = 512
RATES = ((10, 30, 60, 95), (30, 40, 30, 20))


def fixed(index):
    def choose(history, costs, allowed):
        return index if index in allowed else min(allowed, key=costs.__getitem__)
    return choose


def uniform(history, costs, allowed):
    return allowed[len(history) % len(allowed)]


def optimistic(window=None):
    def choose(history, costs, allowed):
        recent = history if window is None else history[-window:]
        counts = [0] * len(costs)
        hits = [0] * len(costs)
        for i, reward in recent:
            counts[i] += 1
            hits[i] += reward
        for i in allowed:
            if not counts[i]:
                return i
        scale = 2 * log(len(recent))
        return max(allowed, key=lambda i: (hits[i] / counts[i] +
                                           sqrt(scale / counts[i])) / costs[i])
    return choose


def policies(index):
    return {"fixed": fixed(index), "uniform": uniform,
            "ucb": optimistic(), "window": optimistic(64)}


def simulate(case, seed):
    rng = random.Random(seed)
    switch = rng.randint(128, 384) if case == "change" else BUDGET
    table = [tuple(int(rng.randrange(100) < p) for p in RATES[t >= switch])
             for t in range(BUDGET)]

    def observe(t, i):
        return table[t][i], False

    # Strong stationary control: best expected rate per unit in expectation
    # over the change distribution, without knowing this trial's change time.
    for name, choose in policies(0 if case == "change" else 3).items():
        run = schedule(COSTS, BUDGET, choose, observe)
        pulls = [sum(i == a for i, _ in run.history) for a in range(len(COSTS))]
        yield (case, seed, switch, name, run.spent, sum(r for _, r in run.history), *pulls)


def benchmark(out):
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow("case seed switch policy spent hits n0 n1 n2 n3".split())
    for case in ("stable", "change"):
        for seed in range(2000, 2064):
            writer.writerows(simulate(case, seed))


if __name__ == "__main__":
    benchmark(sys.stdout)
