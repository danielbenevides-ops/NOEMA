import unittest

from reproduce.check_restart import ROOT, audit, timing
from reproduce.restart import choose, totals


class RestartTest(unittest.TestCase):
    def test_boundary(self):
        rows = [(1, 48, True, True), (2, 49, True, True),
                (3, 31, True, False), (4, 2000, False, False)]
        self.assertEqual(totals(rows,48), (4*128 + (48*3+31)*112, 1))
        self.assertEqual(totals(rows,49)[1], 2)
        self.assertEqual(totals(rows,0), (512,0))

    def test_archive(self):
        trace = (ROOT/"restart-trace.txt").read_text()
        train, test = audit(trace)
        best = choose(train)
        self.assertEqual(best,48)
        runs = []
        for suffix, arch in (("x86","x86_64"), ("arm","aarch64")):
            lines = (ROOT/f"restart-{suffix}.log").read_text().splitlines()
            runs.append(timing(lines,trace,test,best,arch))
            with self.assertRaises(ValueError):
                timing(lines[:-1],trace,test,best,arch)
        self.assertEqual(*runs)
