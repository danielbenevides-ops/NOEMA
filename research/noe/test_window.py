"""NOE computes a single transition. The host owns FIFO order and feedback."""

import random
import unittest
from collections import deque
from pathlib import Path

from language.noema_lang import Mind


SOURCE = Path(__file__).with_name("window.noe").read_text(encoding="utf-8")


def transition(mind, fifo, wins, incoming):
    """Supply pre-event state. Only the host commits the returned counters."""
    mind.sense("wins", wins)
    mind.sense("n", len(fifo))
    mind.sense("incoming", int(incoming))
    mind.sense("full", int(len(fifo) == 32))
    mind.sense("oldest", int(fifo[0]) if fifo else 0)
    return tuple(mind.get(k) for k in ("next_wins", "next_n", "numerator", "denominator"))


class WindowTests(unittest.TestCase):
    def test_all_reachable_counter_transitions(self):
        mind = Mind(SOURCE)
        for n in range(33):
            for wins in range(n + 1):
                for oldest in (0, 1) if n else (0,):
                    if n and not 0 <= wins - oldest < n:
                        continue
                    bits = [] if not n else [oldest] + [1] * (wins - oldest) + [0] * (n - 1 - wins + oldest)
                    for incoming in (0, 1):
                        expected = (bits + [incoming])[-32:]
                        count, size = sum(expected), len(expected)
                        self.assertEqual(transition(mind, bits, wins, incoming),
                                         (count, size, count + 1, size + 2))

    def test_interleaved_histories_against_calibration(self):
        rng = random.Random(21036)
        reference = {}
        mind = Mind(SOURCE)
        states = {}
        for i in range(4096):
            context = rng.choice(("left", "right", "wait"))
            if i % 229 == 0:
                states.pop(context, None)
                reference.pop(context, None)
            fifo, wins = states.get(context, (deque(maxlen=32), 0))
            incoming = bool(rng.getrandbits(1))
            wins, n, num, den = transition(mind, fifo, wins, incoming)
            fifo.append(incoming)
            states[context] = fifo, wins
            reference[context] = (reference.get(context, []) + [incoming])[-32:]
            self.assertEqual((wins, n), (sum(fifo), len(fifo)))
            self.assertEqual(num / den, (1 + sum(reference[context])) / (2 + len(reference[context])))

    def test_equal_counts_need_different_oldest_bits(self):
        mind = Mind(SOURCE)
        a = [1] + [0] * 31
        b = a[::-1]
        self.assertEqual(transition(mind, a, 1, 0)[0], 0)
        self.assertEqual(transition(mind, b, 1, 0)[0], 1)
        # Repeated reads do not constitute another update.
        self.assertEqual(mind.get("next_wins"), 1)
