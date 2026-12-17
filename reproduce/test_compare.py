import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

from reproduce.compare import compare


class NativeComparison(unittest.TestCase):
    def test_compiler_guard(self):
        x86 = Path(__file__).with_name("x86_64.jsonl")
        arm = x86.with_name("arm64.jsonl")
        with self.assertRaisesRegex(ValueError, "Compiler"):
            compare(x86, arm)
        with self.assertRaisesRegex(ValueError, "architecture"):
            compare(x86, x86, descriptive=True)
        with redirect_stdout(StringIO()) as report:
            compare(x86, arm, descriptive=True)
        self.assertIn("Different compilers", report.getvalue())

    def test_matched_archive(self):
        import json
        x86 = Path(__file__).with_name("pinned-x86.jsonl")
        arm = x86.with_name("pinned-arm.jsonl")
        with redirect_stdout(StringIO()):
            compare(x86, arm)
        for path, arch in [(x86, "x86_64"), (arm, "aarch64")]:
            meta, *rows, _ = map(json.loads, path.read_text().splitlines())
            self.assertEqual(meta["target"], arch + "-linux-gnu")
            self.assertEqual(meta["compiler"], "g++ (Debian 14.2.0-19) 14.2.0")
            for row in rows:
                self.assertGreater(row["cpu_s"], 0)
                self.assertGreater(row["wall_s"], 0)
                self.assertGreaterEqual(row["involuntary"], 0)
