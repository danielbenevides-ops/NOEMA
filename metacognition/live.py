"""Closed-loop allocation of real Genesis generations on Linux x86-64."""
import csv
import operator
import random
import sys
import tempfile
from contextlib import ExitStack
from time import perf_counter_ns

from metacognition.costs import fixed, policies
from runtime.budget import schedule
from runtime.genesis_worker import Worker, build

CAP = 4 * 128 + 96 * 112
OPS = (operator.add, operator.xor, operator.mul, lambda a, b: b, operator.sub, operator.and_)


def evaluate(genome, x, y):
    registers = [x, y, 0, 1, 0, 0, 0, 0]
    for k in range(0, 24, 3):
        op, dst, src = genome[k:k+3]
        i = dst % 8
        registers[i] = OPS[op % 6](registers[i], registers[src % 8]) & 255
    return registers[0]


def heldout(genome):
    return sum(evaluate(genome, x, y) == (x*y + x + y) % 256
               for x in range(16, 32) for y in range(16, 32))


def trial(exe, seed, name):
    start = perf_counter_ns()
    with ExitStack() as stack:
        workers = []
        for i in range(1 if name == "single" else 4):
            worker = Worker(exe, seed + i)
            stack.callback(worker.close)
            workers.append(worker)
        initial = [w.score for w in workers]
        best = initial.index(max(initial))
        choices = policies(best)
        choices["single"] = fixed(0)
        choices["greedy"] = lambda *_: max(range(4), key=lambda i: workers[i].score)
        remaining = CAP - len(workers) * 128
        run = schedule([112] * len(workers), 0 if max(initial) == 512 else remaining,
                       choices[name], lambda spent, i: workers[i].advance())
        winner = max(workers, key=lambda w: w.score)
        mutations = sum(w.count for w in workers)
        if mutations != run.spent:
            raise RuntimeError("budget mismatch")
    elapsed = perf_counter_ns() - start
    return [seed, name, len(workers) * 128, mutations, sum(r for _, r in run.history),
            max(initial), winner.score, heldout(winner.genome), winner.genome.hex(),
            "".join(str(i) for i, _ in run.history), elapsed]


def benchmark(out):
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow("seed policy init mutations gains start final heldout genome actions wall_ns".split())
    with tempfile.TemporaryDirectory() as directory:
        exe = build(directory)
        for seed in range(3000, 3256, 4):
            names = [*policies(0), "single", "greedy"]
            random.Random(seed).shuffle(names)
            for name in names:
                writer.writerow(trial(exe, seed, name))
                out.flush()


if __name__ == "__main__":
    benchmark(sys.stdout)
