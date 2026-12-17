import csv
import unittest
from pathlib import Path

from metacognition.learn import CAPS, POLICIES, fit, observations
from runtime.batch import TARGETS


class LearningTests(unittest.TestCase):
    def test_evidence_reverses_decision(self):
        initial = [("new", i % 2) for i in range(32)]
        for hit in (0, 1):
            self.assertEqual(fit(initial + [("flat5", hit)]*32)["flat5"], not hit)

    def test_archive(self):
        for task in TARGETS:
            with Path(__file__).with_name(f"learn_{task}.csv").open() as stream:
                rows = list(csv.reader(stream))[1:]
            self.assertEqual(len(rows), 384)
            self.assertEqual({int(r[0]) for r in rows[:96]}, set(range(50000, 50096)))
            rule = fit(observations(rows[:96]))
            self.assertTrue(rule)
            for cap in CAPS:
                for name in POLICIES:
                    group = [r for r in rows[96:] if r[1:3] == [str(cap), name]]
                    self.assertEqual({int(r[0]) for r in group}, set(range(60000, 66144, 128)))
                    for r in group:
                        self.assertLessEqual(int(r[4]), cap)
                        self.assertEqual((int(r[4])-128*int(r[3])) % 112, 0)
                        self.assertEqual(int(r[3]), r[-1].count("new:"))
                        if int(r[5]):
                            self.assertTrue(r[-1].endswith(":512"))
