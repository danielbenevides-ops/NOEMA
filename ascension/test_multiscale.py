import unittest
import numpy as np
import multiscale as m
from spectral import initialization, radius


class Tests(unittest.TestCase):
    def test_blocks(self):
        raw, _ = initialization(91)
        for pair in m.SCALES:
            w = m.build(raw, (m.OCTA, pair))
            np.testing.assert_array_equal(np.count_nonzero(w, axis=0), 32)
            self.assertFalse(w[:48, 48:].any() or w[48:, :48].any())
            np.testing.assert_allclose([radius(w[:48, :48]), radius(w[48:, 48:])],
                                       pair, rtol=1e-5)

    def test_budget_boundary(self):
        for j in m.SHORT:
            for loss in (20, 21):
                base = np.arange(21, 2010)
                scale = 100/(2*(1024-m.LAGS[j]))
                for count in base:
                    fixed = np.full(5, count*scale)
                    cand = fixed.copy()
                    cand[j] -= loss*scale
                    self.assertEqual(m.utility(cand, fixed) < 0, loss == 21)

    def test_nonfinite(self):
        with self.assertRaises(ValueError):
            m.utility(np.full(5, np.nan), np.zeros(5))
