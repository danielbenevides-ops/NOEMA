import json
import unittest
from pathlib import Path

from reproduce.analyze_parallel import MODES, validate


class ParallelTest(unittest.TestCase):
    def test_balance(self):
        for suffix, arch in (("arm", "aarch64"), ("x86", "x86_64")):
            path = Path(__file__).with_name(f"parallel-{suffix}.jsonl")
            groups = validate(path.read_text().splitlines(), arch)
            self.assertEqual(len(groups), 36)
            for i in range(0, 36, 6):
                orders = {tuple(g) for g in groups[i:i+6]}
                self.assertEqual(len(orders), 6)
                for order in orders:
                    self.assertCountEqual(order, MODES)

    def test_bad_batch(self):
        lines = Path(__file__).with_name("parallel-arm.jsonl").read_text().splitlines()
        row = json.loads(lines[1])
        for changes in (dict(cpus=[9, 9]), dict(raw=row["raw"][:1]), dict(wall=0),
                        dict(raw=[s.replace("4144 seconds", "4256 seconds") for s in row["raw"]])):
            with self.assertRaises(ValueError):
                validate([lines[0], json.dumps(dict(row, **changes)), *lines[2:]], "aarch64")
