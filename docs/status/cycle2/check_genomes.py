"""Independent bounded byte interpreter for PR #10's archived winners."""
import csv
from pathlib import Path
import sys

import numpy as np


def read(path):
    with path.open() as stream:
        return list(csv.DictReader(stream))


def check(root):
    rows = read(root / "live.csv")
    archived = read(root / "audit.csv")
    keys = {(int(r["seed"]), r["policy"]) for r in rows}
    policies = ("fixed", "greedy", "window", "ucb", "uniform", "single")
    if len(rows) != 384 or keys != {(s, p) for s in range(3000, 3256, 4) for p in policies}:
        raise ValueError("incomplete pairs")
    x, y = np.indices((256, 256), dtype=np.uint8)
    target = x * y + x + y
    held, perfect = {}, {}
    for key in sorted({r["genome"] for r in rows}):
        program = bytes.fromhex(key)
        if len(program) != 24:
            raise ValueError("expected eight instructions")
        registers = [x, y, 0, 1, 0, 0, 0, 0]
        registers = [np.asarray(v, dtype=np.uint8) for v in registers]
        for op, dst, src in np.frombuffer(program, dtype=np.uint8).reshape(8, 3).tolist():
            a, b = registers[dst % 8], registers[src % 8]
            registers[dst % 8] = (np.add, np.bitwise_xor, np.multiply,
                                   lambda _, v: v, np.subtract, np.bitwise_and)[op % 6](a, b)
        match = registers[0] == target
        held[key] = int(match[16:32, 16:32].sum())
        if held[key] == 256:
            perfect[key] = int(match.sum())
    for r in rows:
        if held[r["genome"]] != int(r["heldout"]):
            raise ValueError("held-out mismatch")
        if int(r["mutations"]) != 112 * len(r["actions"]) or int(r["mutations"]) + int(r["init"]) > 11264:
            raise ValueError("budget mismatch")
    if len(archived) != len(perfect) or perfect != {r["genome"]: int(r["correct_65536"]) for r in archived}:
        raise ValueError("archive mismatch")
    print("distinct finalists", len(held), "perfect held-out", len(perfect),
          "perfect full domain", sum(v == 65536 for v in perfect.values()))
    for p in policies:
        print(p, sum(r["policy"] == p and held[r["genome"]] == 256 for r in rows))


if __name__ == "__main__":
    check(Path(sys.argv[1]))
