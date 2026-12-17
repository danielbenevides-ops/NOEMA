import json
from pathlib import Path
import unittest

import numpy as np

import transfer as t


class TransferTests(unittest.TestCase):
    def test_xor_labels(self):
        tokens = np.array([1, 0, 0, 1, 1, 1])
        _, _, labels = t.fit_sequence(np.eye(2), np.eye(2), tokens, tokens, -3, xor=True)
        np.testing.assert_array_equal(labels, [0, 1, 1])

    def test_exhaustion_keeps_incumbent(self):
        def score(pair):
            return int(pair[0] != t.OCTA)
        run = t.choose("wiring", score, np.random.default_rng(23))
        self.assertEqual(len(run["log"]), 12)
        self.assertEqual(run["best"], tuple(run["log"][0][:2]))

    def test_replay(self):
        rows = Path(__file__).with_name("transfer.jsonl").read_text().splitlines()
        self.assertEqual(len(rows), 20)
        for seed, line in enumerate(rows, 400):
            row = json.loads(line)
            self.assertEqual(row["seed"], seed)
            for i, mode in enumerate(t.MODES):
                run = row["runs"][mode]
                counts = {t.START: row["runs"]["fixed"]["valid"]}
                counts.update({(c, r): n for c, r, n in run["log"]})
                self.assertEqual(len(counts), [1, 4, 13, 13, 13][i])
                replay = t.choose(mode, counts.__getitem__, np.random.default_rng([seed, 91, i]))
                self.assertEqual(replay["log"], run["log"])
                self.assertEqual(list(replay["best"]), run["best"])
                self.assertEqual(replay["valid"], run["valid"])
