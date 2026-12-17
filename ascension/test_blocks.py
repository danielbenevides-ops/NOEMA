import csv
import unittest
from pathlib import Path


class BlockArchiveTests(unittest.TestCase):
    def setUp(self):
        with Path(__file__).with_name("blocks.csv").open() as f:
            rows = list(csv.reader(f))
        self.stats = {r[1]: tuple(map(int, r[2:])) for r in rows if r[0] == "S"}
        self.trials = [r for r in rows if r[0] == "B"]

    def test_accounting(self):
        self.assertEqual(len(self.stats), 5)
        self.assertEqual(sum((s[0]-1)*36 for s in self.stats.values()), 2088)
        for n, full, partial, blocks in self.stats.values():
            self.assertLessEqual(full+partial, (n-1)*36)
            self.assertLessEqual(8*full+partial, blocks)
            self.assertLessEqual(blocks, 8*full+7*partial)
        self.assertEqual(self.stats["echo"], (16, 20, 197, 861))

    def test_paired_trials(self):
        expected = {(name, layer, r) for name in self.stats
                    for layer in (4, 24) for r in range(5)}
        for row in self.trials:
            expected.remove((row[1], int(row[2]), int(row[3])))
            self.assertEqual(sorted(row[7]), list("0123"))
            self.assertEqual(len(row), 12)
            self.assertTrue(all(int(t)>0 for t in row[8:]))
        # Recorded difference between reduction orders, not a safety tolerance.
        self.assertEqual(max(float(r[6]) for r in self.trials), 4.76837e-6)
        self.assertFalse(expected)
