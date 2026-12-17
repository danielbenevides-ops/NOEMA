import unittest

import numpy as np

from differential import fit_sequence
from topology import BLOCK, SEEDS, WIDTH, masks, matrices, trial


class TopologyTests(unittest.TestCase):
    def test_connectivity(self):
        for seed in SEEDS:
            m = masks(np.random.default_rng(seed))
            octa = m["octa"][::BLOCK, ::BLOCK]
            self.assertEqual(np.triu(octa).sum(), 12)
            np.testing.assert_array_equal(octa, octa.T)
            self.assertFalse(octa.diagonal().any())
            self.assertFalse(np.array_equal(m["cycle"], m["cycle"].T))
            self.assertFalse(np.array_equal(m["octa"], m["shuffle"]))
            for name, w in matrices(seed):
                degree = WIDTH if name == "dense" else 4 * BLOCK
                for axis in (0, 1):
                    np.testing.assert_array_equal(np.count_nonzero(w, axis=axis), degree)
                np.testing.assert_allclose(np.linalg.norm(w, axis=1), .8, atol=2e-7)

    def test_alignment_and_reset(self):
        tokens = np.arange(6)
        table = np.eye(6, dtype='f')
        for offset in (1, -3):
            _, h, y = fit_sequence(table, np.eye(6, dtype='f'), tokens, tokens, offset)
            start = max(0, -offset)
            expected = np.zeros(6, 'f')
            for t, token in enumerate(tokens):
                expected = np.tanh(expected + table[token])
                if start <= t < len(tokens) - max(0, offset):
                    np.testing.assert_allclose(h[t-start], expected)
                    self.assertEqual(y[t-start], tokens[t+offset])
            self.assertEqual(len(y), 6 - abs(offset))

    def test_ridge_solution(self):
        # One-hot states scaled by tanh(1), each observed exactly once.
        tokens = np.array([0, 1, 2, 0])
        w, _, _ = fit_sequence(np.eye(3, dtype='f'), np.zeros((3, 3), 'f'),
                               tokens, tokens)
        a = np.tanh(1.)
        expected = np.roll(np.eye(3), 1, axis=0) * a / (1 + a*a)
        np.testing.assert_allclose(w, expected, atol=1e-7)

    def test_repeatability(self):
        self.assertEqual(trial(120), trial(120))
