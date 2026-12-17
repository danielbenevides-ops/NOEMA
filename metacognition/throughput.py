"""Serial, paired wall-clock benchmark. One result per request."""
import csv
import random
import sys
import tempfile
from contextlib import ExitStack
from time import monotonic_ns

from metacognition.costs import optimistic
from runtime.batch import Process, Search, build_pool

LIMIT = 32_000_000
BLOCK = 8
FIELDS = "repeat block policy seed starts mutations batches score genome ontime exact elapsed_ns overhead_ns".split()


def run(workers, oracle, seed, policy):
    start = monotonic_ns()
    deadline = start + LIMIT
    starts = mutations = batches = 0
    history = []
    choose = optimistic()
    best = (-1, b"")
    stale = 0
    for worker in workers:
        if starts and monotonic_ns() >= deadline:
            break
        worker.reset(seed + starts, deadline)
        starts += 1
        best = max(best, (worker.score, worker.genome))
    while best[0] < 512 and monotonic_ns() < deadline:
        i = choose(history, (1,)*4, range(4)) if policy == "ucb" else 0
        w = workers[i]
        if (policy.startswith("restart") and w.count >= 112 * int(policy[7:])) or (
                policy.startswith("stale") and stale >= int(policy[5:])):
            if starts == 128:
                break
            w.reset(seed + starts, deadline)
            starts += 1
            stale = 0
            best = max(best, (w.score, w.genome))
            continue
        size = 1 if policy == "step" else 128 if policy == "single" else 8
        before, score = w.count, w.score
        w.advance(size, deadline)
        delta = w.count - before
        mutations += delta
        batches += 1
        history.append((i, int(w.score > score)))
        stale = 0 if w.score > score else stale + delta // 112
        best = max(best, (w.score, w.genome))
        if not delta or w.count == 224000:
            break
    ontime = int(monotonic_ns() <= deadline and best[0] == 512)
    exact = oracle.verify(best[1]) if ontime else 0
    return [seed, starts, mutations, batches, best[0], best[1].hex(), ontime, exact,
            monotonic_ns() - start]


def block(paths, seeds, name):
    if name == "cold":
        return [block(paths, [s], "single")[0] for s in seeds]
    start = monotonic_ns()
    with ExitStack() as stack:
        oracle = Process(paths[1])
        stack.callback(oracle.close)
        workers = []
        for _ in range(4 if name == "ucb" else 1):
            w = Search(paths[0])
            stack.callback(w.close)
            workers.append(w)
        rows = [run(workers, oracle, s, name) for s in seeds]
    overhead = monotonic_ns() - start - sum(row[-1] for row in rows)
    return [row + [overhead if i == 0 else 0] for i, row in enumerate(rows)]


def benchmark(out, names, first, blocks, rep):
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(FIELDS)
    with tempfile.TemporaryDirectory() as d:
        paths = build_pool(d)
        rng = random.Random(first + rep)
        for b in rng.sample(range(blocks), blocks):
            seeds = [first + 128 * (b * BLOCK + i) for i in range(BLOCK)]
            for name in rng.sample(names, len(names)):
                for row in block(paths, seeds, name):
                    writer.writerow([rep, b, name, *row])
                out.flush()


PILOT = ["step", "single", "ucb", "restart16", "restart32", "stale8", "stale16"]
TEST = ["cold", "step", "single", "ucb", "restart8", "restart32", "stale8"]

if __name__ == "__main__":
    if sys.argv[1] == "pilot":
        benchmark(sys.stdout, PILOT, 4000, 4, 0)
    else:
        benchmark(sys.stdout, TEST, 20000, 12, int(sys.argv[1]))
