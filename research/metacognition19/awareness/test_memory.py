import unittest
from dataclasses import FrozenInstanceError

from awareness.memory import Episode, EpisodicMemory


class EpisodicMemoryTest(unittest.TestCase):
    def test_exact_chronological_recall_with_repeated_events(self):
        memory = EpisodicMemory()
        memory.remember("A", "move", -1)
        memory.remember("a", "wait", 1)
        memory.remember("A", "move", -1)
        memory.remember("A", "wait", 0.25)
        self.assertEqual(memory.recall("missing"), [])
        self.assertEqual(memory.recall("A"), [
            Episode("A", "move", -1.0),
            Episode("A", "move", -1.0),
            Episode("A", "wait", 0.25),
        ])

    def test_global_eviction_ignores_reads(self):
        memory = EpisodicMemory(2)
        memory.remember("A", "one", 0)
        memory.remember("B", "two", 1)
        memory.recall("A")
        memory.remember("B", "three", 2)
        self.assertEqual(memory.recall("A"), [])
        self.assertEqual(len(memory), 2)

    def test_forget_all_and_only_matching_events_and_preserve_bound(self):
        memory = EpisodicMemory(3)
        for context in ("A", "AA", "A"):
            memory.remember(context, "move", 0)
        self.assertEqual(memory.forget("A"), 2)
        self.assertEqual(memory.forget("A"), 0)
        self.assertEqual(memory.recall("AA"), [Episode("AA", "move", 0)])
        for i in range(3):
            memory.remember("A", "retry", i)
        self.assertEqual(memory.recall("AA"), [])
        self.assertEqual(len(memory), 3)

    def test_snapshot_does_not_mutate_memory(self):
        memory = EpisodicMemory()
        memory.remember("A", "wait", 1)
        snapshot = memory.recall("A")
        with self.assertRaises(FrozenInstanceError):
            snapshot[0].outcome = -1
        snapshot.clear()
        self.assertEqual(memory.recall("A"), [Episode("A", "wait", 1)])

    def test_invalid_record_does_not_evict_valid_event(self):
        memory = EpisodicMemory(1)
        memory.remember("A", "wait", 1)
        for value in (float("nan"), float("inf"), -float("inf")):
            with self.assertRaises(ValueError):
                memory.remember("A", "move", value)
        for args in [(None, "move", 0), ("A", 1, 0), ("A", "move", True)]:
            with self.assertRaises(TypeError):
                memory.remember(*args)
        self.assertEqual(memory.recall("A"), [Episode("A", "wait", 1)])

    def test_capacity(self):
        for bad in (0, -1):
            with self.assertRaises(ValueError):
                EpisodicMemory(bad)
        for bad in (1.5, True):
            with self.assertRaises(TypeError):
                EpisodicMemory(bad)
        memory = EpisodicMemory()
        for i in range(100):
            memory.remember("A", "wait", i)
        self.assertEqual(len(memory), 64)
        self.assertEqual(memory.recall("A")[0].outcome, 36)


if __name__ == "__main__":
    unittest.main()
