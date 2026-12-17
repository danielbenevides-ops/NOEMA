"""Replay the historical Genesis experiment. Run from the repository root."""
import hashlib
import json
import math
import platform
import random
import re
import statistics
import subprocess
import tempfile
from pathlib import Path

SOURCE = Path("genesis/genesis.cpp")
ROW = re.compile(r"(\d+) initial (\d+) final (\d+) heldout (\d+)/256 candidates (\d+) seconds (\S+)")


def parse(raw):
    scores, times = [], []
    for line in raw.splitlines():
        match = ROW.fullmatch(line)
        if not match:
            raise ValueError(line)
        seed, start, end, hits, count = map(int, match.groups()[:-1])
        seconds = float(match[6])
        if not (seed == len(scores) + 1 and start <= end <= 512 and hits <= 256
                and count <= 224000 and count % 112 == 0
                and (count == 0) == (start == 512)
                and (end == 512 or count == 224000)
                and math.isfinite(seconds) and seconds > 0):
            raise ValueError(line)
        scores.append((seed, start, end, hits, count))
        times.append(seconds)
    if len(scores) != 5:
        raise ValueError("Expected seeds 1 through 5")
    return scores, sum(times)


def main(*, measure_load=False):
    metadata = {}
    if measure_load:
        import os
        import resource
        import time

        affinity = sorted(os.sched_getaffinity(0))
        if len(affinity) != 1:
            raise ValueError("Pin this process to one logical CPU")
        metadata.update(cpu=affinity[0], load1=os.getloadavg()[0],
                        target=subprocess.check_output(["g++", "-dumpmachine"], text=True).strip())

    variants = {"baseline": ["-O3"], "native": ["-O3", "-march=native"]}
    rng = random.Random(8)
    totals = {name: [] for name in variants}
    reference = None
    print(json.dumps(dict(sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
                          platform=platform.platform(), python=platform.python_version(),
                          compiler=subprocess.check_output(["g++", "--version"], text=True).splitlines()[0],
                          flags=variants, order_seed=8, **metadata)))
    with tempfile.TemporaryDirectory() as tmp:
        for name, flags in variants.items():
            subprocess.run(["g++", *flags, SOURCE, "-o", Path(tmp, name)], check=True, timeout=60)
        for trial in range(7):
            for name in rng.sample(list(variants), 2):
                metrics = {}
                if measure_load:
                    before = resource.getrusage(resource.RUSAGE_CHILDREN)
                    start = time.perf_counter()
                raw = subprocess.check_output([Path(tmp, name)], text=True, timeout=30)
                if measure_load:
                    wall = time.perf_counter() - start
                    after = resource.getrusage(resource.RUSAGE_CHILDREN)
                    cpu = (after.ru_utime - before.ru_utime) + (after.ru_stime - before.ru_stime)
                    metrics.update(wall_s=wall, cpu_s=cpu, involuntary=after.ru_nivcsw - before.ru_nivcsw)
                print(json.dumps(dict(trial=trial, variant=name, raw=raw, **metrics)), flush=True)
                scores, elapsed = parse(raw)
                if reference is None:
                    reference = scores
                if scores != reference:
                    raise SystemExit("Seed results diverged across builds or repetitions")
                totals[name].append(elapsed)
    summary = {k: dict(median_s=statistics.median(v), worst_s=max(v)) for k, v in totals.items()}
    matched = sum(s[-1] for s in reference) == 58912 and all(s[3] == 256 for s in reference)
    print(json.dumps(dict(summary=summary, historical_match=matched)))
    if not matched:
        raise SystemExit("Historical counts or held-out scores differ")


if __name__ == "__main__":
    main()
