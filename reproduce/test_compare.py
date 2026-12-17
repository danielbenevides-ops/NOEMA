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
