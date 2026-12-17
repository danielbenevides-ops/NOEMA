"""Independent offline Python cross-check of the timed native verifier."""
import sys

from metacognition.live import evaluate
from metacognition.paired import load


def recheck(paths):
    audited = {}
    count = 0
    for rows in load(paths).values():
        for row in rows:
            if not int(row["ontime"]):
                if int(row["exact"]):
                    raise ValueError("late credit")
                continue
            count += 1
            g = bytes.fromhex(row["genome"])
            if g not in audited:
                audited[g] = all(evaluate(g, x, y) == (x*y + x + y) % 256
                                 for x in range(256) for y in range(256))
            if audited[g] != int(row["exact"]):
                raise ValueError(f"oracle mismatch on {g.hex()}")
    print(count, "checks,", len(audited), "unique genomes,", sum(audited.values()), "exact")


if __name__ == "__main__":
    recheck(sys.argv[1:])
