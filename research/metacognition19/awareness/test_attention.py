import unittest
from itertools import permutations

from awareness.attention import select


class AttentionTests(unittest.TestCase):
    def test_budget_and_order(self):
        signals = {"heat": 0.5, "error": 1, "goal": 0.8, "idle": 0}
        original = signals.copy()
        self.assertEqual(select(signals), ["error", "goal", "heat"])
        self.assertEqual(select(signals, 1), ["error"])
        self.assertEqual(select(signals, 99), ["error", "goal", "heat", "idle"])
        self.assertEqual(signals, original)

    def test_ties_across_cutoff_are_independent_of_insertion_order(self):
        for names in permutations(["c", "b", "a", "á"]):
            signals = dict.fromkeys(names, 0.5)
            self.assertEqual(select(signals, 2), ["a", "b"])

    def test_empty_and_zero_limit(self):
        self.assertEqual(select({}), [])
        self.assertEqual(select({"goal": 1.0}, 0), [])

    def test_invalid_limit(self):
        for limit in (True, 1.0, "1", None):
            with self.subTest(limit=limit), self.assertRaises(TypeError):
                select({}, limit)
        with self.assertRaises(ValueError):
            select({}, -1)

    def test_invalid_signals(self):
        for signals in (None, [], {1: 0.5}, {"a": False}, {"a": "1"}, {"a": None}):
            with self.subTest(signals=signals), self.assertRaises(TypeError):
                select(signals)

    def test_invalid_scores_are_never_hidden_by_budget(self):
        for value in (-0.1, 1.1, float("nan"), float("inf"), -float("inf")):
            for limit in (0, 1, 3):
                with self.subTest(value=value, limit=limit), self.assertRaises(ValueError):
                    select({"valid": 1, "invalid": value}, limit)


if __name__ == "__main__":
    unittest.main()
