import json
from pathlib import Path
import unittest

from qwen_states import measure


class StateTests(unittest.TestCase):
    def test_metrics(self):
        a = [1.] * 2048
        b = a.copy()
        b[:2] = [1.0001, 3.]
        record = measure("sample", [a, b, b])
        self.assertEqual(record['transitions'][0][:2], [2, 1])
        self.assertEqual(record['transitions'][1], [0, 0, 0.])
        with self.assertRaises(ValueError):
            measure("invalid", [a, [float('nan')]*2048])

    def test_archive(self):
        lines = Path(__file__).with_name('qwen.jsonl').read_text().splitlines()
        data = {r['prompt']: r for r in map(json.loads, lines)}
        self.assertEqual(len(data), 8)
        for r in data.values():
            self.assertEqual(len(r['transitions']), r['tokens']-1)
            for changed, large, ratio in r['transitions']:
                self.assertTrue(0 <= large <= changed <= 2048 and ratio >= 0)
        self.assertTrue(all(t[0] == 0 for t in data['repeat_input']['transitions']))
        final = [t[0] for name,r in data.items() if not name.endswith('_input')
                 for t in r['transitions']]
        self.assertEqual((len(final), final.count(2048), min(final)), (115,113,1949))


class ReplayTests(unittest.TestCase):
    def test_layer_archive(self):
        lines = Path(__file__).with_name('layers.jsonl').read_text().splitlines()
        rows = [json.loads(line) for line in lines]
        self.assertEqual([r["tokens"] for r in rows], [6, 5, 6])
        for row in rows:
            self.assertEqual(len(row['layers']), 36)
            self.assertEqual(len(row['reference']), row['tokens'])
            for minimum, sparse, equal in row['layers']:
                self.assertTrue(128 < minimum <= 2048)
                self.assertEqual(sparse, 0)
                self.assertTrue(0 <= equal < row['tokens'])
            self.assertEqual(sum(l[2] for l in row['layers']),
                             14 if row['prompt'] == 'repeat' else 0)
            for cosine, error in row['reference']:
                self.assertTrue(.999 < cosine <= 1 and 0 < error < .05)
