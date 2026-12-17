"""Offline, after scheduling. Deduplicate genomes, not trial results."""
import csv
import sys

from metacognition.live import evaluate
from metacognition.summary import groups


def audit(out):
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(["genome", "correct_65536"])
    winners = {r["genome"] for group in groups("live.csv").values()
               for r in group.values() if int(r["heldout"]) == 256}
    for key in sorted(winners):
        genome = bytes.fromhex(key)
        correct = sum(evaluate(genome, x, y) == (x*y + x + y) % 256
                      for x in range(256) for y in range(256))
        writer.writerow([key, correct])


if __name__ == "__main__":
    audit(sys.stdout)
