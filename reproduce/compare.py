"""Compare two native Genesis archives, excluding timing from equality."""
import json
import statistics
import argparse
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


def compare(x86, arm, *, descriptive=False):
    left, right = read(x86, "x86_64"), read(arm, "aarch64")
    if left[1] != right[1] or (left[0] != right[0] and not descriptive):
        raise ValueError(f"Compiler or seed mismatch: {left[:2]} vs {right[:2]}")
    if left[0] != right[0]:
        print(f"Different compilers: {left[0]} vs {right[0]}. Host timings only.")
    print("Matched source and per-seed results across 28 runs.")
    print("| Host | Build | Median ms | Worst ms |")
    print("|---|---|---:|---:|")
    for host, data in [("x86-64", left), ("ARM64", right)]:
        for name, values in data[2].items():
            print(f"| {host} | {name} | {1000*statistics.median(values):.3f} | {1000*max(values):.3f} |")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("x86")
    parser.add_argument("arm")
    parser.add_argument("--descriptive", action="store_true",
                        help="Allow different compilers for descriptive host timings only")
    compare(**vars(parser.parse_args()))
