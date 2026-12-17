import unittest
from collections import Counter
from metacognition.utility import action, learn, validation, TARGETS, rows, LIMIT, CAP


class UtilityTests(unittest.TestCase):
    def test_penalty(self):
        r = dict(state="gain5",keep=0,reset=1,kc=100,rc=200)
        self.assertEqual(learn({"a":[r]},Counter(gain5=-3),0)[1],-3)

    def test_reversal(self):
        a = dict(state="flat5",keep=1,reset=0,kc=200,rc=200)
        b = dict(a,keep=0,reset=1)
        self.assertEqual(learn({"a":[a,b]},Counter(flat5=4),0)[1:3],(0,2))

    def test_balance(self):
        for depth in (2,3):
            adv,_ = validation(depth)
            cost,gain,_,_,m = learn({t:rows(t,depth) for t in TARGETS},adv,1)
            self.assertEqual(gain,sum((action(s,m[s])-action(s,0))*v for s,v in adv.items()))
            self.assertTrue(LIMIT-2*CAP < cost <= LIMIT)
