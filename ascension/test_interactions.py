import unittest
from statistics import median
from interaction_summary import records


class InteractionTests(unittest.TestCase):
    def test_selector_over_validation_only(self):
        rows = list(records('hybrid.csv'))
        self.assertEqual(len(rows), 228)
        for i in range(12):
            group = rows[i*19:(i+1)*19]
            self.assertEqual([r[0] for r in group], list("BBBBBAASBBBBBAAAXXX"))
            self.assertEqual([int(r[1]) for r in group],
                             [1400+i]*8 + [1500+i]*8 + [1600+i]*3)
            timing = [median(int(r[3+m]) for r in group[:5]) for m in range(4)]
            for task in range(4):
                counts = [sum(int(r[3+4*m+task]) for r in group[5:7]) for m in range(4)]
                eligible = [m for m in range(4) if max(counts)-counts[m] <= 30]
                self.assertEqual(int(group[7][2+task]), min(eligible,key=timing.__getitem__))

    def test_held_out_counts(self):
        expected = {(s,h,d) for s in range(1700,1712) for h in (4,6) for d in (11,19,27)}
        for row in records("learn.csv"):
            seed, shift, d, *values = map(int,row)
            expected.remove((seed,shift,d))
            self.assertEqual(len(values),22)
            self.assertTrue(all(v>0 for v in values[:6]))
            self.assertTrue(all(0<=v<=1536 for v in values[6:]))
            if d<24:
                self.assertEqual(values[6:10], [1536]*4)
            else:
                self.assertLess(values[6], 1536)
            self.assertEqual(values[10],1536)
        self.assertFalse(expected)

    def test_pilot_accuracies(self):
        def original(name):
            return [row for row in records(name) if row[0]=='A']
        self.assertEqual(original('hybrid_pilot.csv'),original('hybrid.csv'))
