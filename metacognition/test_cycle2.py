import io
import platform
import signal
import subprocess
import tempfile
import unittest

from metacognition.costs import benchmark, optimistic
from metacognition.live import CAP, heldout, trial
from metacognition.summary import ROOT, groups
from runtime.budget import schedule
from runtime.genesis_worker import build


class BudgetTests(unittest.TestCase):
    def test_refuses_invalid_before_execution(self):
        for costs, budget, arm in [([0], 2, 0), ([True], 2, 0), ([1], -2, 0),
                                   ([1], 1, False), ([1, 3], 2, 1)]:
            with self.assertRaises(ValueError):
                schedule(costs, budget, lambda *_: arm, None)

    def test_stop_and_remainder(self):
        def observe(spent, arm):
            return 1, spent >= 2

        for budget, spent in [(0, 0), (3, 2), (12, 4)]:
            run = schedule([2], budget, optimistic(), observe)
            self.assertEqual(run.spent, spent)
            self.assertEqual(len(run.history), spent // 2)

    def test_window_discards_old_observations(self):
        past = ((0, 1),) * 100 + ((1, 1),) * 64
        self.assertEqual(optimistic(64)(past, (1, 1), (0, 1)), 0)
        self.assertEqual(optimistic()(past, (1, 1), (0, 1)), 1)

    def test_cost_replay(self):
        out = io.StringIO()
        benchmark(out)
        self.assertEqual(out.getvalue().encode(), (ROOT / "costs.csv").read_bytes())

    def test_live_archive(self):
        data = groups("live.csv")
        self.assertEqual(set(data), {"fixed", "single", "uniform", "greedy", "ucb", "window"})
        for name, group in data.items():
            for seed, row in group.items():
                self.assertEqual(int(row["init"]), 128 if name == "single" else 512)
                self.assertEqual(int(row["mutations"]), 112 * len(row["actions"]))
                remaining = CAP - int(row["init"]) - int(row["mutations"])
                self.assertGreaterEqual(remaining, 0)
                if remaining >= 112:
                    self.assertEqual(row["final"], "512")
                self.assertEqual(heldout(bytes.fromhex(row["genome"])), int(row["heldout"]))
                if name == "greedy":
                    self.assertEqual(row["actions"], data["fixed"][seed]["actions"])


@unittest.skipUnless(platform.system() == "Linux" and platform.machine() == "x86_64",
                     "worker requires Linux x86-64")
class WorkerTests(unittest.TestCase):
    def test_worker_and_filter(self):
        with tempfile.TemporaryDirectory() as directory:
            exe = build(directory)
            row = trial(exe, 3000, "window")
            self.assertEqual(row[3], len(row[9]) * 112)
            self.assertEqual(row[7], heldout(bytes.fromhex(row[8])))
            # Probe a harmless syscall outside the allowlist in a fresh process.
            subprocess.run(["g++", "-include", str(ROOT.parent / "runtime/limits.h"),
                            "-x", "c++", "-", "-o", str(exe)], check=True,
                           input=b"int main(){confine(); syscall(SYS_getpid);}")
            self.assertEqual(subprocess.run([exe], timeout=3).returncode, -signal.SIGSYS)
