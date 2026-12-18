import unittest
from native_summary import read


class NativeArchive(unittest.TestCase):
    def test_disjoint_and_complete(self):
        for path, labels, layers, methods in [
            ('native.csv', ('echo', 'sequence'), (4, 24), 3),
            ('holdout.csv', ('mixed', 'code'), (12, 35), 4),
        ]:
            expected = {(p, l, n, i) for p in labels for l in layers
                        for n in (1, 2, 4, 8, 16) for i in range(5)}
            setups = {}
            for p, l, n, i, setup, error, order, times in read(path):
                expected.remove((p, l, n, i))
                self.assertEqual(error, 0)
                self.assertEqual(len(times), methods)
                self.assertEqual(sorted(map(int, order)), list(range(methods)))
                self.assertGreater(min(*times, setup), 0)
                self.assertEqual(setups.setdefault((p, l, n), setup), setup)
            self.assertFalse(expected)
