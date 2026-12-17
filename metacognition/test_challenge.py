import csv
import io
import unittest
from metacognition.challenge import CAP, LIMIT, error, generate


class ChallengeTests(unittest.TestCase):
    def test_only_avoidable_failures(self):
        for k in (0,1):
            for r in (0,1):
                self.assertEqual(error("flat5",k,r), k*(1-r))
                self.assertEqual(error("gain5",k,r), r*(1-k))

    def test_adapts_within_budget(self):
        out = io.StringIO()
        generate("adaptive",lambda t,s: ("flat5",int(t=="curve"),0,CAP,CAP),out)
        rows = list(csv.DictReader(io.StringIO(out.getvalue())))
        self.assertEqual(len(rows), LIMIT//(2*CAP))
        self.assertGreater(sum(r["task"]=="curve" for r in rows),len(rows)//2)

    def test_invalid_cost(self):
        with self.assertRaises(ValueError):
            generate("cyclic",lambda t,s: ("flat5",1,0,CAP+1,1),io.StringIO())
