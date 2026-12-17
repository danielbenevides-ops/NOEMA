import unittest
from unittest.mock import patch
from metacognition.selective import branch, select


class SelectiveTests(unittest.TestCase):
    def test_no_future_labels(self):
        rows = [dict(seed=i, state="flat5" if i%2 else "gain5",
                     keep=0, reset=i%2) for i in range(36)]
        chosen = [r["seed"] for r in select(rows)]
        self.assertEqual(chosen[12:], list(range(13,36,2)))
        for r in rows[12:]:
            r["reset"] = 1-r["reset"]
        self.assertEqual(chosen, [r["seed"] for r in select(rows)])

    def test_late_action(self):
        for depth in (2,3):
            def fake(w,v,seed,cap,policy,choose):
                self.assertEqual([choose("flat5", 4096) for _ in range(4)],
                                 [False]*(depth-1)+[True]*(5-depth))
                return [0,0,0,0,4096,0]
            with patch("metacognition.selective.trial", fake):
                self.assertEqual(branch(None,None,1,depth,True)[0],"flat5")

    def test_early_success(self):
        with patch("metacognition.selective.trial", return_value=[0,0,0,0,240,1]):
            self.assertEqual(branch(None,None,1,3,True),("none",1,240))
