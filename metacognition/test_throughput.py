import platform
import tempfile
import unittest
from pathlib import Path
from time import monotonic_ns

from metacognition.paired import load
from runtime.batch import Process, Search, build_pool
from runtime.genesis_worker import Worker, build


class ArchiveTests(unittest.TestCase):
    def test_paired_and_accounted(self):
        groups = load(sorted(Path(__file__).parent.glob("timing[012].csv")))
        for (name, _), rows in groups.items():
            self.assertEqual(len(rows), 24)
            for row in rows:
                self.assertGreater(int(row["elapsed_ns"]), 0)
                self.assertGreaterEqual(int(row["overhead_ns"]), 0)
                self.assertEqual(int(row["mutations"]) % 112, 0)
                self.assertEqual(len(bytes.fromhex(row["genome"])), 24)
                self.assertLessEqual(int(row["exact"]), int(row["ontime"]))
                if int(row["ontime"]):
                    self.assertEqual(int(row["score"]), 512)
                if name in ("cold", "single", "step"):
                    self.assertEqual(int(row["starts"]), 1)


@unittest.skipUnless(platform.system() == "Linux" and platform.machine() == "x86_64",
                     "worker requires Linux x86-64")
class PersistentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        directory = tempfile.TemporaryDirectory()
        cls.addClassCleanup(directory.cleanup)
        cls.search, cls.verify = build_pool(directory.name)
        cls.old = build(directory.name)

    def test_batch_matches_original_after_reset(self):
        w = Search(self.search)
        self.addCleanup(w.close)
        for seed in (3000, 3001, 3000, 70000):
            ref = Worker(self.old, seed)
            self.addCleanup(ref.close)
            end = monotonic_ns() + 1_000_000_000
            w.reset(seed, end)
            for size in (0, 1, 8, 32, 128):
                if size:
                    w.advance(size, end)
                    for _ in range(size):
                        if ref.score == 512:
                            break
                        ref.advance()
                self.assertEqual((ref.genome, ref.score, ref.count),
                                 (w.genome, w.score, w.count))

    def test_boundaries(self):
        w = Search(self.search)
        self.addCleanup(w.close)
        w.reset(3000, monotonic_ns() + 100_000_000)
        for n in (True, 0, -1, 129):
            with self.assertRaises(ValueError):
                w.advance(n, monotonic_ns())
        w.advance(8, monotonic_ns() - 1)
        self.assertEqual(w.count, 0)
        with self.assertRaises(TimeoutError):
            w.read(monotonic_ns() - 1)

    def test_oracle(self):
        v = Process(self.verify)
        self.addCleanup(v.close)
        # r2 = x, r2 *= y, r0 += y, r0 += r2. Copy r0 to itself for padding.
        program = bytes([3, 2, 0, 2, 2, 1, 0, 0, 1, 0, 0, 2] + [3, 0, 0]*4)
        self.assertEqual(v.verify(program), 1)
        self.assertEqual(v.verify(bytes(24)), 0)
        self.assertEqual(v.verify(program), 1)
        with self.assertRaises(ValueError):
            v.verify(b"")
