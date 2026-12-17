import json
from pathlib import Path
import unittest

import numpy as np

import module_search as m
from spectral import initialization, radius
from transfer import recurrent, START


class ModuleTests(unittest.TestCase):
    def test_partition_equivalence(self):
        raw, _ = initialization(1100)
        np.testing.assert_array_equal(m.build(raw, m.FIXED), recurrent(raw, START))
        self.assertEqual(len(set(m.SPACE)), 8)
        for g in m.SPACE:
            w = m.build(raw, g)
            self.assertEqual(sum(g), 96)
            self.assertEqual(np.count_nonzero(w), sum(d*d*2//3 for d in g))
            i = 0
            for d in g:
                self.assertAlmostEqual(radius(w[i:i+d, i:i+d]), 1.4, places=5)
                self.assertFalse(w[i:i+d, :i].any() or w[i:i+d, i+d:].any())
                i += d

    def test_selection_replay(self):
        rows = Path(__file__).with_name("module_results.jsonl").read_text().splitlines()
        self.assertEqual(len(rows), 16)
        for i, line in enumerate(rows):
            r = json.loads(line)
            valid = {m.SPACE[int(k)]: 100*np.mean(v, axis=0)/(1024-m.LAGS)
                     for k, v in r["validation"].items()}
            for mode in ("local", "random"):
                g, history = m.search(lambda p: m.utility(valid[p], valid[m.FIXED]),
                                      900+i, mode == "local")
                self.assertEqual(list(g), r["selected"][mode])
                self.assertEqual(history, r["logs"][mode])
                self.assertEqual(len(set(history)), 5)
