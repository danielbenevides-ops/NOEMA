import unittest
from metacognition.horizon import planner, transitions


class HorizonTests(unittest.TestCase):
    def test_future_gain(self):
        decide = planner({"new": {"hit": 1, "fail": 1},
                          "flat": {"promising": 1}, "promising": {"hit": 1}})
        self.assertFalse(decide("flat", 896))
        self.assertTrue(decide("flat", 1024))
        self.assertFalse(decide("flat", 1792))

    def test_training_only(self):
        row = [1, 2, "test", 1, 2, 0, 0, "", "new:320 flat5:320"]
        with self.assertRaises(ValueError):
            transitions([row])
        row[2] = "train"
        self.assertEqual(transitions([row]), {"new": {"flat5": 1}})
