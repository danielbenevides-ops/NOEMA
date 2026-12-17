import unittest
from metacognition.acquire import acquire, METHODS, LIMIT, CAP, rows, TARGETS


class AcquisitionTests(unittest.TestCase):
    def test_no_peeking(self):
        class Unreadable:
            def __len__(self):
                return 100
            def __getitem__(self, i):
                raise AssertionError("read before reservation")
        for method in METHODS:
            result = acquire({"t": Unreadable()}, method, 0, 2*CAP-1)
            self.assertEqual(result[0], 0)

    def test_reservation(self):
        row = dict(kc=CAP,rc=CAP,keep=0,reset=1,state="flat5")
        for method in METHODS:
            spent, hits, _, margin = acquire({"t":[row,row]},method,1,2*CAP)
            self.assertEqual((spent,hits,margin["flat5"]), (2*CAP,1,1))

    def test_adaptation(self):
        def queue(hit):
            return [dict(kc=1000,rc=1000,keep=0,reset=hit,state="gain5")]*300
        for better in (0,1):
            q = {t:queue(int(t==better)) for t in (0,1)}
            _,_,pulls,_ = acquire(q,"thompson",42)
            self.assertGreater(pulls[better],pulls[1-better])

    def test_caps(self):
        for depth in (2,3):
            q = {t:rows(t,depth) for t in TARGETS}
            for method in METHODS:
                spent, *_ = acquire(q,method,0)
                self.assertTrue(LIMIT-2*CAP < spent <= LIMIT)
