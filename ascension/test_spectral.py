import json
from pathlib import Path
import unittest

import numpy as np

import spectral as s
from topology import initialization


class SpectralTests(unittest.TestCase):
    def test_all_genomes_and_mutations(self):
        self.assertEqual(len(set(s.SPACE)), 265)
        np.testing.assert_array_equal(s.mask(s.OCTA), initialization(200)[1]["octa"])
        for code in s.SPACE:
            m = s.mask(code)
            self.assertFalse(m.diagonal().any())
            for axis in (0, 1):
                np.testing.assert_array_equal(m.sum(axis=axis), 64)
            for child in s.neighbors(code):
                self.assertEqual(sum(a != b for a, b in zip(code, child)), 2)
                self.assertIn(code, s.neighbors(child))
        with self.assertRaises(ValueError):
            s.mask("012345")

    def test_complex_pair_and_invalid_radius(self):
        w = np.array([[0, -2], [2, 0]], dtype='f')
        result, rho = s.rescale(w, 1.1)
        self.assertAlmostEqual(rho, 1.1, places=6)
        np.testing.assert_allclose(result, w * .55)
        for target in (0, -1, np.nan, np.inf):
            with self.assertRaises(ValueError):
                s.rescale(w, target)
        with self.assertRaises(ValueError):
            s.rescale(np.zeros_like(w), 1)

    def test_budget_and_rollback(self):
        for local in (True, False):
            seen = []

            def score(code):
                seen.append(code)
                return 5 if len(seen) <= 2 else 2

            run = s.search(score, np.random.default_rng(3), local)
            self.assertEqual(len(set(seen)), s.BUDGET + 1)
            self.assertEqual(len(seen), s.BUDGET + 1)
            self.assertTrue(all(step[-1] == s.OCTA for step in run["history"]))
            with self.assertRaises(ValueError):
                s.search(score, None, local, len(s.SPACE))

    def test_archive_can_reach_entire_space(self):
        run = s.search(lambda c: int(c), np.random.default_rng(9), True, 264)
        self.assertEqual(run["best"], max(s.SPACE))
        seen = {s.OCTA}
        for parent, code, _, best in run["history"]:
            self.assertIn(parent, seen)
            self.assertIn(code, s.neighbors(parent))
            self.assertNotIn(code, seen)
            seen.add(code)
            self.assertEqual(best, max(seen))

    def test_archived_decisions(self):
        for target, seeds in s.COHORTS.items():
            path = Path(__file__).with_name(f"rho-{target}.jsonl")
            rows = [json.loads(line) for line in path.read_text().splitlines()]
            self.assertEqual([r["seed"] for r in rows], list(seeds))
            for row in rows:
                self.assertEqual(row["target"], target)
                self.assertEqual(row["local"]["initial"], row["random"]["initial"])
                for series in row["sweep"].values():
                    self.assertEqual(len(series), 1 + len(s.GRID))
                    np.testing.assert_allclose([pair[0] for pair in series[1:]],
                                               s.GRID, rtol=1e-5)
                streams = np.random.SeedSequence(row["seed"]).spawn(8)
                for name, stream in zip(("local", "random"), streams[6:]):
                    run = row[name]
                    scores = {s.OCTA: run["initial"]}
                    scores.update({code: count for _, code, count, _ in run["history"]})
                    self.assertEqual(len(scores), s.BUDGET + 1)
                    replay = s.search(scores.__getitem__, np.random.default_rng(stream),
                                      name == "local")
                    self.assertEqual(replay["history"], run["history"])
                    self.assertEqual(replay["best"], run["best"])
                    self.assertAlmostEqual(run["rho"], target, places=5)
