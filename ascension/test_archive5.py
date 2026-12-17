"""Independent replay of cycle 5 from validation counts, without test scores."""
import json
from fractions import Fraction
from pathlib import Path
import unittest
from unittest.mock import patch

import multiscale as m


def key(genome):
    code, scale = genome
    return code, tuple(scale) if isinstance(scale, list) else scale


class ArchiveTests(unittest.TestCase):
    def test_integer_guard_and_exact_ranking(self):
        rows = Path(__file__).with_name("multiscale.jsonl").read_text().splitlines()
        self.assertEqual(len(rows), 12)
        for i, line in enumerate(rows):
            row = json.loads(line)
            self.assertEqual(row["seeds"], [600+i, 700+i])
            self.assertEqual(row["test_seed"], 800+i)
            pooled = {}
            for genome, counts in row["validation"]:
                self.assertEqual(len(counts), 2)
                self.assertNotIn(key(genome), pooled)
                pooled[key(genome)] = [sum(pair) for pair in zip(*counts)]

            def score(g, guard=True):
                c = pooled[g]
                if guard and any(pooled[m.START][j] - c[j] > 20 for j in (0, 1, 4)):
                    return -1
                return 50 * (Fraction(c[2], 2034) + Fraction(c[3], 2030))

            for mode in ("joint", "random"):
                pool = [m.START, m.SPLIT]
                for code, scales, value in row["logs"][mode]:
                    genome = code, tuple(scales)
                    self.assertNotIn(genome, pool)
                    pool.append(genome)
                    self.assertAlmostEqual(value, float(score(genome)), places=11)
                self.assertEqual(len(pool), 10)
                for suffix in ("", "_free"):
                    winner = max(pool, key=lambda g: score(g, guard=not suffix))
                    self.assertEqual(key(row["chosen"][mode+suffix]), winner)

    def test_test_scores_cannot_influence_selection(self):
        def simulate(test_value):
            def factory(seed, build, length=2048):
                if seed == 800:
                    return lambda genome, task: test_value
                self.assertIn(seed, (600, 700))
                self.assertEqual(length, 1024)
                return lambda genome, task: 500 + int(genome == m.SPLIT)

            with patch.object(m, "evaluator", side_effect=factory):
                return m.trial(0)

        low, high = simulate(0), simulate(2000)
        self.assertNotEqual(low.pop("counts"), high.pop("counts"))
        self.assertEqual(low, high)
        self.assertEqual(low["chosen"]["joint"], m.SPLIT)
