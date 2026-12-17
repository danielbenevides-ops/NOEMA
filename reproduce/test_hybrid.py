import unittest

from reproduce.ablation import reduced
from reproduce.check_hybrid import ROOT, audit, hybrid_row, limit, load, times


class HybridTest(unittest.TestCase):
    def test_boundary(self):
        self.assertEqual(limit(415,7,7),8)
        self.assertEqual(limit(416,8,8),28)
        self.assertEqual(limit(416,7,7),16)
        self.assertEqual(limit(415,8,7),16)
        self.assertEqual(limit(415,7,8),12)

    def test_archives(self):
        raw = load()
        results = audit(raw)
        self.assertEqual([int(results[m][1].sum()) for m in (0,8,-2)],[443,154,279])
        for name, arch in [("arm","aarch64"),("x86","x86_64")]:
            lines = (ROOT/f"{name}.log").read_text().splitlines()
            times(lines,arch,raw)
            with self.assertRaises(ValueError):
                times(lines[:-1],arch,raw)
        for line in raw[-2]:
            _,g,hit,_ = hybrid_row(line)
            self.assertEqual(reduced(line,(0,1,2)),(g,hit,False))
            self.assertLessEqual(reduced(line,())[0],g)

    def test_rescue_and_corruption(self):
        line = load()[-2][6975-6001]
        self.assertEqual(hybrid_row(line)[:3],(6975,68,True))
        for bad in [line.replace("360,8,16","360,8,17"),line.replace("360,8,16","360,7,16"),
                    line.split("|")[0]+"|"]:
            with self.assertRaises(ValueError):
                hybrid_row(bad)
