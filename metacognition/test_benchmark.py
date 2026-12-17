import io
import unittest
from pathlib import Path

from metacognition.benchmark import TRAIN, TEST, benchmark, commit, ucb, uniform
from runtime.allocation import allocate


class AllocationTests(unittest.TestCase):
    def test_budget_and_history(self):
        for budget in (0, 1, 3, 64, 65, 512):
            calls = []

            def policy(t, pulls, rewards):
                self.assertIsInstance(pulls, tuple)
                self.assertIsInstance(rewards, tuple)
                self.assertEqual(sum(pulls), t)
                self.assertEqual(sum(rewards), len(calls))
                return ucb(t, pulls, rewards)

            def observe(t, arm):
                calls.append(t)
                return 1

            result = allocate(policy, observe, 4, budget)
            self.assertEqual(calls, list(range(budget)))
            self.assertEqual(sum(result.pulls), budget)

    def test_bad_inputs(self):
        for arms, budget in [(0, 4), (4, -1), (True, 2), (2, 1.5)]:
            with self.assertRaises(ValueError):
                allocate(uniform, None, arms, budget)
        for arm in (-1, 4, False, 1.5):
            with self.assertRaises(ValueError):
                allocate(lambda *_: arm, None, 4, 1)
        for reward in (-1, 2, True, 0.5):
            with self.assertRaises(ValueError):
                allocate(uniform, lambda *_: reward, 4, 1)

    def test_no_future_information(self):
        def decisions(change):
            choices = []

            def observe(t, i):
                choices.append(i)
                return int(t >= 100 and change and i == 2)

            allocate(ucb, observe, 4, 200)
            return choices

        a, b = decisions(False), decisions(True)
        self.assertEqual(a[:101], b[:101])
        self.assertNotEqual(a, b)

    def test_policies(self):
        def reward(t, i):
            return int(i == 2 and t < 64)

        self.assertEqual(allocate(commit, reward, 4, 128).pulls, (16, 16, 80, 16))
        self.assertEqual(allocate(uniform, reward, 4, 128).pulls, (32,) * 4)
        self.assertEqual(allocate(ucb, reward, 4, 5).pulls, (1, 1, 2, 1))

    def test_replay(self):
        self.assertTrue(set(TRAIN).isdisjoint(TEST))
        output = io.StringIO()
        benchmark(output, io.StringIO())
        self.assertEqual(output.getvalue().encode(),
                         Path(__file__).with_name("results.csv").read_bytes())


if __name__ == "__main__":
    unittest.main()
