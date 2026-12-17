import unittest
from metacognition.regret import decide, TARGETS, HELD_OUT


class RegretTests(unittest.TestCase):
    def test_override_both_directions(self):
        self.assertTrue(decide("gain5", 3712, {"3712gain5": 2}))
        self.assertFalse(decide("flat5", 3712, {"3712flat5": -2}))

    def test_fallback_and_split(self):
        self.assertTrue(decide("flat6", 3712, {}))
        self.assertFalse(decide("gain5", 10880, {"10880gain5": 1}))
        self.assertFalse(set(TARGETS) & set(HELD_OUT))

    def test_reference_forms(self):
        for x in range(256):
            for y in range(256):
                self.assertEqual((x-y)**2, x*x+y*y-2*x*y)
                self.assertEqual(x*y-x, x*(y-1))
                self.assertEqual((x^y)+x, x+(y^x))
