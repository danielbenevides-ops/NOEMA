import unittest
from statistics import mean

from clock_summary import read, replay, accuracy


class ClockTests(unittest.TestCase):
    def test_budget_and_selection(self):
        rows = read()
        self.assertEqual(set(rows), set(range(1200,1212)) | set(range(1300,1312)))
        for seed, row in rows.items():
            size = 5 if seed < 1300 else 6
            self.assertEqual(len(row['paths']), 2)
            for i, path in enumerate(row['paths']):
                self.assertEqual(path[0], 0)
                self.assertEqual(len(set(path)), 7)
                self.assertEqual(len(path), 7)
                if not i:
                    for j, child in enumerate(path[1:], 1):
                        self.assertTrue(any(child//size == p//size or child%size == p%size
                                            for p in path[:j]))
                self.assertEqual(replay(row, path)[0], row['test'][3+i][0])

    def test_cost_and_controls(self):
        for seed, r in read().items():
            self.assertEqual(len(r['times']), 5)
            self.assertTrue(all(len(t)==len(r['test']) and min(t)>0 for t in r['times']))
            self.assertEqual(r['test'][0][1], 4608)
            self.assertEqual(r['test'][1][1], 2688)
            if seed >= 1300:
                self.assertEqual(r['test'][2][1], 1536)
                self.assertEqual(r['test'][6][2:], [1533,1531,1529,1527])

    def test_reranking_without_cost(self):
        # Frozen proposal pools only. This does not replay a different search.
        for r in read().values():
            base = accuracy(r['valid'][0][1:], 768)
            def free(c):
                acc = accuracy(r['valid'][c][1:], 768)
                if any(acc[i] < base[i]-1 for i in (0,1)):
                    return -1
                return mean(acc[2:])
            for path in r['paths']:
                self.assertEqual(replay(r, path)[0], max(path,key=free))
