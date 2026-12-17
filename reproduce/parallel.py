"""Linux fixed-work replay. Each timed batch launches two Genesis processes."""
import hashlib
import itertools
import json
import os
import platform
import random
import resource
import subprocess
import tempfile
import time
from pathlib import Path
from statistics import median

from reproduce.analyze_load import EXPECTED
from reproduce.contention import FLAGS, SHA, SOURCE, parse

MODES = ("serial", "shared", "split")
COMPILER = "g++ (Debian 14.2.0-19) 14.2.0"


def schedule():
    rng = random.Random(805)
    for block in range(6):
        orders = list(itertools.permutations(MODES))
        rng.shuffle(orders)
        for i, order in enumerate(orders):
            for mode in order:
                yield block, i, mode


def batch(exe, mode, primary):
    cpus = [primary, 1-primary if mode == "split" else primary]
    procs, outputs = [], []
    before = resource.getrusage(resource.RUSAGE_CHILDREN)
    start = time.perf_counter()
    try:
        for cpu in cpus:
            child = subprocess.Popen(["taskset", "-c", str(cpu), exe],
                                     stdout=subprocess.PIPE, text=True)
            procs.append(child)
            if mode == "serial":
                outputs.append(child.communicate(timeout=5)[0])
        if mode != "serial":
            if procs[0].poll() is not None:
                raise RuntimeError("no overlap")
            outputs = [p.communicate(timeout=5)[0] for p in procs]
        wall = time.perf_counter() - start
        after = resource.getrusage(resource.RUSAGE_CHILDREN)
        if any(p.returncode for p in procs):
            raise RuntimeError("worker failed")
    finally:
        for p in procs:
            if p.poll() is None:
                p.kill()
                p.communicate()
    for raw in outputs:
        if parse(raw)[0] != EXPECTED:
            raise ValueError(raw)
    cpu = after.ru_utime-before.ru_utime + after.ru_stime-before.ru_stime
    return dict(wall=wall, cpu=cpu, cpus=cpus, raw=outputs)


def run():
    compiler = subprocess.check_output(["g++", "--version"], text=True).splitlines()[0]
    if compiler != COMPILER or hashlib.sha256(SOURCE.read_bytes()).hexdigest() != SHA:
        raise ValueError("unexpected compiler or source")
    if not {0, 1} <= os.sched_getaffinity(0):
        raise RuntimeError("requires CPUs 0 and 1")
    with tempfile.TemporaryDirectory() as tmp:
        exe = Path(tmp, "genesis")
        subprocess.run(["g++", *FLAGS["native"], SOURCE, "-o", exe], check=True, timeout=60)
        print(json.dumps(dict(compiler=compiler, sha=SHA, flags=FLAGS["native"],
                              host=platform.platform(), python=platform.python_version(), seed=805)))
        batch(exe, "split", 0)
        previous = 0
        for block, i, mode in schedule():
            if block != previous:
                time.sleep(1)
                previous = block
            load = os.getloadavg()[0]
            result = batch(exe, mode, i % 2)
            print(json.dumps(dict(block=block, i=i, mode=mode, load=load, **result)), flush=True)


if __name__ == "__main__":
    run()
