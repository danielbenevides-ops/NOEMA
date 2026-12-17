"""Compare two native Genesis archives, excluding timing from equality."""
import json
import statistics
import sys
from pathlib import Path

from reproduce.genesis import parse

SHA = "575bc1d53e1d54c4d9f024e65185cfdacd0ba27bd0c135606934f55455277a50"


def read(path, arch):
    meta, *runs, summary = map(json.loads, Path(path).read_text().splitlines())
    if meta["sha256"] != SHA or f"-{arch}-" not in meta["platform"]:
        raise ValueError(f"Unexpected source or architecture in {path}")
    flags = {"baseline": ["-O3"], "native": ["-O3", "-march=native"]}
    if meta["flags"] != flags or not summary["historical_match"]:
        raise ValueError("Unexpected flags or historical mismatch")
    pending = {(i, name) for i in range(7) for name in flags}
    times = {name: [] for name in flags}
    reference = None
    for row in runs:
        name = row["variant"]
        pending.remove((row["trial"], name))
        scores, elapsed = parse(row["raw"])
        if reference is None:
            reference = scores
        if scores != reference or sum(s[-1] for s in scores) != 58912 or any(
                s[3] != 256 for s in scores):
            raise ValueError(f"Divergent scores in {path}: {scores}")
        times[name].append(elapsed)
    if pending:
        raise ValueError(f"Missing runs: {pending}")
    return meta["compiler"], reference, times


def compare(x86, arm):
    left, right = read(x86, "x86_64"), read(arm, "aarch64")
    if left[:2] != right[:2]:
        raise ValueError(f"Compiler or seed mismatch: {left[:2]} vs {right[:2]}")
    print("Matched compiler, source and per-seed results across 28 runs.")
    print("| Host | Build | Median ms | Worst ms |")
    print("|---|---|---:|---:|")
    for host, data in [("x86-64", left), ("ARM64", right)]:
        for name, values in data[2].items():
            print(f"| {host} | {name} | {1000*statistics.median(values):.3f} | {1000*max(values):.3f} |")


if __name__ == "__main__":
    compare(*sys.argv[1:])
