import json
import unittest
from pathlib import Path

from reproduce.analyze_load import validate


class LoadTest(unittest.TestCase):
    def test_archives(self):
        for suffix, arch in (("arm", "aarch64"), ("x86", "x86_64")):
            lines = Path(__file__).with_name(f"load-{suffix}.jsonl").read_text().splitlines()
            rows = validate(lines, arch)
            self.assertEqual(len(rows), 128)
            for block in range(4):
                for build in ("native", "baseline"):
                    group = [r for r in rows if r["block"] == block and r["build"] == build]
                    self.assertEqual(len(group), 16)
                    self.assertEqual(sum(r["added"] for r in group[::2]), 4)
                    for a, b in zip(group[::2], group[1::2]):
                        self.assertEqual(a["pair"], b["pair"])
                        self.assertNotEqual(a["added"], b["added"])

    def test_invalid(self):
        lines = Path(__file__).with_name("load-arm.jsonl").read_text().splitlines()
        row = json.loads(lines[1])
        for invalid in (lines[:-1], lines + lines[-1:], [lines[0], lines[2], lines[1], *lines[3:]],
                        [lines[0], json.dumps(dict(row, cpu=-1)), *lines[2:]]):
            with self.assertRaises(ValueError):
                validate(invalid, "aarch64")
