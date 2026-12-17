import unittest
from metacognition.perception import features, fit


class PerceptionTests(unittest.TestCase):
    def test_future_excluded(self):
        h = [(a, 5, 2500) for a in (320,330,334,334,512)]
        self.assertEqual(features(h), [5,2500,0,-4,1])
        self.assertEqual(features(h[:3]), [0]*5)

    def test_refinement(self):
        rows = [dict(state="flat5",unique=2,keep=1,reset=0),
                dict(state="flat5",unique=6,keep=0,reset=1)]
        self.assertEqual([fit(rows,"unique")(r) for r in rows],[False,True])
        self.assertEqual([fit(rows,"base")(r) for r in rows],[True,True])
