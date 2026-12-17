import json
import unittest
from pathlib import Path

from reproduce.check_distinct import validate


class DistinctTest(unittest.TestCase):
    def test_cross_host(self):
        results = []
        for suffix, arch in (("arm", "aarch64"), ("x86", "x86_64")):
            lines = Path(__file__).with_name(f"distinct-{suffix}.jsonl").read_text().splitlines()
            records, times = validate(lines, arch)
            self.assertEqual(set(records), set(range(1001, 1193)))
            self.assertEqual([len(t) for t in times.values()], [24, 24])
            results.append(records)
        self.assertEqual(*results)

    def test_corruption(self):
        lines = Path(__file__).with_name("distinct-x86.jsonl").read_text().splitlines()
        row = json.loads(lines[1])
        for key, value in [(0, "1002"), (3, "255"), (4, "65535"), (5, "10751"), (6, "00"*24)]:
            raw = row["raw"][0].splitlines()
            fields = raw[0].split()
            fields[key] = value
            raw[0] = " ".join(fields)
            changed = dict(row, raw=["\n".join(raw), *row["raw"][1:]])
            with self.assertRaises(ValueError):
                validate([lines[0], json.dumps(changed), *lines[2:]], "x86_64")
