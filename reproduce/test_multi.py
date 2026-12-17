import unittest

from reproduce.check_multi import ROOT, TASKS, audit, compare_seed, generate10, load, timing


class MultiTest(unittest.TestCase):
    def test_source(self):
        self.assertIn("elite.insert",generate10("full"))
        self.assertNotIn("elite",generate10("simple"))
        with self.assertRaises(ValueError):
            generate10("invalid")

    def test_native_archives(self):
        raw=load()
        records=audit(raw)
        self.assertEqual(set(records),set(TASKS))
        for a,v,b,w in records.values():
            self.assertEqual(len(a),384)
            self.assertTrue((b<=a).all())
            self.assertTrue((w<=v).all())
        for suffix,arch in (("arm","aarch64"),("x86","x86_64")):
            lines=(ROOT/f"{suffix}.log").read_text().splitlines()
            timing(raw,lines,arch)
            with self.assertRaises(ValueError):
                timing(raw,lines[:-1],arch)

    def test_corruption(self):
        raw=load()
        full,simple=(raw["sum",a][0] for a in ("full","simple"))
        with self.assertRaises(ValueError):
            compare_seed("product",8001,full,simple)
        with self.assertRaises(ValueError):
            compare_seed("sum",8001,full,simple.replace("65536","65535"))
        with self.assertRaises(ValueError):
            compare_seed("sum",8002,full,simple)
