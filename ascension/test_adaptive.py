import unittest
from adaptive_summary import read


class AdaptiveArchive(unittest.TestCase):
    def test_complete_pairs(self):
        cases = {"echo", "python", "portuguese", "pattern", "numbers", "newcode", "mixed"}
        expected = {(p, layer, r) for p in cases for layer in (4, 24) for r in range(5)}
        for p, layer, n, hits, skips, r, order, times in read():
            expected.remove((p, layer, r))
            self.assertTrue(0 <= skips <= hits < n <= 16)
            self.assertEqual(sorted(order), list("0123"))
            self.assertEqual(len(times), 4)
            self.assertGreater(min(times), 0)
        self.assertFalse(expected)

    def test_repeat_is_not_sufficient(self):
        for p, layer, n, hits, skips, *_ in read():
            if p == "mixed" or (p == "echo" and layer == 24):
                self.assertEqual(skips, 0)
            if p == "echo" and layer == 4:
                self.assertEqual((hits, skips), (3, 3))
