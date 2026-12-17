"""Paired scheduler comparison. Run as python3 -m metacognition.benchmark."""
import csv
import random
import sys
from math import log, sqrt
from statistics import mean

from runtime.allocation import allocate

BUDGET = 512
TRAIN = range(16)
TEST = range(1000, 1064)
# Rates before and after the midpoint, in percent.
CASES = {
    "stable": ((20, 40, 60, 80), (20, 40, 60, 80)),
    "flat": ((50, 50, 50, 50), (50, 50, 50, 50)),
    "switch": ((20, 40, 60, 80), (80, 60, 40, 20)),
}


def trace(case, seed):
    rng = random.Random(seed)
    phases = CASES[case]
    return tuple(tuple(int(rng.randrange(100) < rate)
                       for rate in phases[t >= BUDGET // 2])
                 for t in range(BUDGET))


def uniform(t, pulls, rewards):
    return t % len(pulls)


def commit(t, pulls, rewards):
    # Sample each arm 16 times, then keep the same empirical winner.
    if t < 16 * len(pulls):
        return uniform(t, pulls, rewards)
    if t == 16 * len(pulls):
        return max(range(len(pulls)), key=rewards.__getitem__)
    return max(range(len(pulls)), key=pulls.__getitem__)


def ucb(t, pulls, rewards):
    if 0 in pulls:
        return pulls.index(0)
    scale = 2 * log(t)
    return max(range(len(pulls)),
               key=lambda i: rewards[i] / pulls[i] + sqrt(scale / pulls[i]))


def fit_fixed(case):
    totals = [0] * len(CASES[case][0])
    for seed in TRAIN:
        for row in trace(case, seed):
            for i, reward in enumerate(row):
                totals[i] += reward
    return max(range(len(totals)), key=totals.__getitem__)


def benchmark(output, summary):
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(["case", "seed", "policy", "reward", "pulls", "hits"])
    for case in CASES:
        arm = fit_fixed(case)
        policies = {"fixed": lambda t, p, r: arm, "uniform": uniform,
                    "commit": commit, "ucb": ucb}
        scores = {name: [] for name in policies}
        for seed in TEST:
            table = trace(case, seed)
            for name, policy in policies.items():
                result = allocate(policy, lambda t, i: table[t][i], len(table[0]), BUDGET)
                total = sum(result.rewards)
                scores[name].append(total)
                writer.writerow([case, seed, name, total,
                                 " ".join(map(str, result.pulls)),
                                 " ".join(map(str, result.rewards))])
        for name, values in scores.items():
            delta = [a - b for a, b in zip(scores["ucb"], values)]
            print(case, name, "mean", mean(values), "min", min(values),
                  "worst UCB delta", min(delta), "wins", sum(x > 0 for x in delta),
                  file=summary)


if __name__ == "__main__":
    benchmark(sys.stdout, sys.stderr)
