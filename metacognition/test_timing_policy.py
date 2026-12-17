import unittest
from metacognition.timing_policy import fit


def sample(base, early, middle, late, keep):
    return {"0":dict(hit=base,g2="2:0:5",g4="4:0:5",g8="8:0:5"),
            "2":dict(hit=early),"4":dict(hit=middle),
            "8":dict(hit=late),"-1":dict(hit=keep)}


class TimingTests(unittest.TestCase):
    def test_delay(self):
        self.assertEqual(fit([sample(0,1,1,0,1)]),{"8:0:5":False})

    def test_middle(self):
        self.assertEqual(fit([sample(0,1,1,0,0)]),{"4:0:5":True})

    def test_early(self):
        self.assertEqual(fit([sample(0,1,0,0,0)]),{"2:0:5":True})

    def test_tie(self):
        self.assertEqual(fit([sample(1,1,1,1,1)]),{})
