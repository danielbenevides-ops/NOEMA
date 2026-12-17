import unittest
from collections import namedtuple

from awareness.reflection import needs_revision


Episode = namedtuple("Episode", "action outcome")


class ReflectionTests(unittest.TestCase):
    def test_insufficient_evidence(self):
        for history in ([], [Episode("a", 0)], [Episode("b", 0)] * 2):
            with self.subTest(history=history):
                self.assertFalse(needs_revision(history, "a"))

    def test_other_actions_do_not_clear_or_extend_streak(self):
        history = [Episode("a", 0.0), Episode("b", 1), Episode("a", 0)]
        before = history.copy()
        self.assertTrue(needs_revision(history, "a"))
        self.assertFalse(needs_revision(history, "b"))
        self.assertEqual(history, before)

    def test_success_clears_streak_until_two_more_failures(self):
        history = []
        for outcome, expected in zip([0, 0, 0, 1, 0, 0],
                                     [False, True, True, False, False, True]):
            history.append(Episode("a", outcome))
            self.assertIs(needs_revision(history, "a"), expected)

    def test_invalid_outcome_is_not_interpreted_as_failure(self):
        for outcome in (None, -1, 0.25, float("nan"), "0"):
            with self.subTest(outcome=outcome), self.assertRaises(ValueError):
                needs_revision([Episode("a", 0), Episode("a", outcome)], "a")

    def test_invalid_action(self):
        with self.assertRaises(TypeError):
            needs_revision([], None)


if __name__ == "__main__":
    unittest.main()
