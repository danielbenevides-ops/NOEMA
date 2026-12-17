import unittest

from reproduce.check_stagnation import ROOT, calibration, choose, paired, timings, verify
from reproduce.stagnation import stop


class StagnationTest(unittest.TestCase):
    def test_deadline(self):
        self.assertEqual(stop([],8),8)
        self.assertEqual(stop([8,16],8),24)
        self.assertEqual(stop([9],8),8)
        self.assertEqual(stop(list(range(8,97,8)),8),96)
        self.assertEqual(stop([5],0),48)

    def test_archives(self):
        data = (ROOT/"calibration.txt").read_text()
        best = choose(calibration(data.splitlines()))
        self.assertEqual(best,8)
        for line in data.splitlines():
            verify(line,-1)
        raw = {0:(ROOT/"fixed.txt").read_text().splitlines(True),
               best:(ROOT/"adaptive.txt").read_text().splitlines(True)}
        g,v,h,w = paired(raw,best)
        self.assertEqual((len(g),sum(v),sum(w)),(1024,353,114))
        for suffix, arch in (("x86","x86_64"),("arm","aarch64")):
            lines = (ROOT/f"{suffix}.log").read_text().splitlines()
            timings(lines,arch,best,data,raw)
            with self.assertRaises(ValueError):
                timings(lines[:-1],arch,best,data,raw)
        raw[best][0],raw[best][1] = raw[best][1],raw[best][0]
        with self.assertRaises(ValueError):
            paired(raw,best)
