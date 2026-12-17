import unittest
from unittest.mock import patch

import numpy as np

import differential as d


class ProjectionTests(unittest.TestCase):
    def test_exact_small_integers_and_cutoff(self):
        w = np.asfortranarray(np.arange(48, dtype='f').reshape(3, 16))
        x = np.zeros((5, 16), 'f')
        x[2:, 0] = -3
        x[3:, 1:3] = 4
        x[4] = 7
        for method, calls in (("incremental", 19), ("hybrid", 1)):
            with patch.object(d, "saxpy", wraps=d.saxpy) as update:
                np.testing.assert_array_equal(d.project(w, x, method), x @ w.T)
                self.assertEqual(update.call_count, calls)

    def test_float_drift_and_reset(self):
        rng = np.random.default_rng(733)
        w = np.asfortranarray(rng.standard_normal((33, 64), dtype='f'))
        x = rng.standard_normal((257, 64), dtype='f')
        for t in range(1, len(x)):
            x[t, 1:] = x[t-1, 1:]
        for method in ("incremental", "hybrid"):
            for seq in (x, x[::-1]):
                actual = d.project(w, seq, method)
                np.testing.assert_allclose(actual, seq.astype('d') @ w.T, atol=5e-5)

    def test_cancellation_is_not_bit_exact(self):
        w = np.ones((1, 1), 'f')
        x = np.array([[2**26], [1]], 'f')
        self.assertEqual(d.project(w, x, "incremental")[1, 0], 0)
        self.assertEqual(d.project(w, x, "hybrid")[1, 0], 1)

    def test_reject_bad_trace(self):
        for x in (np.ones((1, 2), 'f'), np.ones((2, 3), 'f'),
                  np.full((2, 2), np.nan, 'f'), np.ones((2, 2), 'd')):
            with self.assertRaises(ValueError):
                d.measure("invalid", 0, np.ones((2, 2), 'f'), x)
