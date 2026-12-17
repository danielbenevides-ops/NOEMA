"""Paired Linux Genesis replay with a bounded same-CPU competitor."""
import hashlib
import json
import os
import platform
import random
import resource
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from reproduce.compare import SHA
from reproduce.genesis import SOURCE, parse
from reproduce.pinned import snapshot

FLAGS = {"baseline": ["-O3"], "native": ["-O3", "-march=native"]}
WORKER = """
import signal
signal.alarm(3)
print("ready", flush=True)
while True:
    pass
"""


def schedule():
    rng = random.Random(804)
    for block in range(4):
        pairs = [(build, first) for build in FLAGS for first in (0, 1) for _ in range(4)]
        rng.shuffle(pairs)
        for pair, (build, first) in enumerate(pairs):
            for added in (first, 1 - first):
                yield block, pair, build, added


def measure(binary, added):
    proc = None
    try:
        if added:
            proc = subprocess.Popen([sys.executable, "-I", "-S", "-c", WORKER],
                                    stdout=subprocess.PIPE)
            if proc.stdout.readline() != b"ready\n":
                raise RuntimeError("competitor failed")
        before = resource.getrusage(resource.RUSAGE_CHILDREN)
        start = time.perf_counter()
        raw = subprocess.check_output([binary], timeout=5, text=True)
        wall = time.perf_counter() - start
        after = resource.getrusage(resource.RUSAGE_CHILDREN)
        if proc and proc.poll() is not None:
            raise RuntimeError("competitor expired")
    finally:
        if proc:
            proc.terminate()
            proc.wait()
            proc.stdout.close()
    cpu = (after.ru_utime - before.ru_utime) + (after.ru_stime - before.ru_stime)
    return dict(raw=raw, wall=wall, cpu=cpu, switches=after.ru_nivcsw-before.ru_nivcsw)


def run():
    if hashlib.sha256(SOURCE.read_bytes()).hexdigest() != SHA:
        raise ValueError("unexpected Genesis source")
    with tempfile.TemporaryDirectory() as tmp:
        for name, flags in FLAGS.items():
            subprocess.run(["g++", *flags, SOURCE, "-o", Path(tmp, name)], check=True, timeout=60)
        first = snapshot()
        time.sleep(1)
        last = snapshot()
        eligible = os.sched_getaffinity(0)
        idle = {}
        for i in eligible & first.keys() & last.keys():
            ticks = last[i][0] - first[i][0]
            if ticks > 0:
                idle[i] = (last[i][1] - first[i][1]) / ticks
        chosen = max(sorted(idle), key=idle.get) if idle else min(eligible)
        os.sched_setaffinity(0, {chosen})
        print(json.dumps(dict(host=platform.platform(), sha=SHA, seed=804, flags=FLAGS,
                              compiler=subprocess.check_output(["g++", "--version"], text=True).splitlines()[0],
                              python=platform.python_version(), chosen=chosen, idle=idle)))
        for name in FLAGS:
            parse(subprocess.check_output([Path(tmp, name)], text=True, timeout=5))
        previous = 0
        for block, pair, name, added in schedule():
            if block != previous:
                time.sleep(2)
                previous = block
            load = os.getloadavg()[0]
            result = measure(Path(tmp, name), added)
            print(json.dumps(dict(block=block, pair=pair, build=name, added=added,
                                  load=load, **result)), flush=True)
            parse(result["raw"])


if __name__ == "__main__":
    run()
