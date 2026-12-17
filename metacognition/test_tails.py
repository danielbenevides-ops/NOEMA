import csv
import unittest
from pathlib import Path

from metacognition.horizon import planner, training
from metacognition.tails import model


class TailTests(unittest.TestCase):
    def test_offsets(self):
        rows = [[1, 1024, "train", 1, 128+112*k, 1, 0, "", "new:512"]
                for k in (1, 7, 8)]
        _, tails = model(rows)
        self.assertEqual(tails["new"], [0]+[1/3]*6+[2/3])
        rows[0][4] += 1
        with self.assertRaises(ValueError):
            model(rows)

    def test_decision(self):
        data = model(training("poly"))
        self.assertTrue(any(planner(data[0])(s, 1552) != planner(*data)(s, 1552)
                            for s in data[0]))

    def test_archive(self):
        with Path(__file__).with_name("tails.csv").open() as f:
            rows = list(csv.DictReader(f))
        keys = set()
        for r in rows:
            self.assertLessEqual(int(r["spent"]), int(r["cap"]))
            self.assertEqual((int(r["spent"])-128*int(r["starts"])) % 112, 0)
            keys.add((int(r["seed"]), int(r["cap"]), r["policy"]))
        self.assertEqual(len(rows), 384)
        self.assertEqual(keys, {(120000+128*i,c,p) for i in range(32)
                               for c in (2576,3712,10880)
                               for p in ("single","stale8","horizon","partial")})
