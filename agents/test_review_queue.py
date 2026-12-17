import unittest
from review_queue import review_queue
class Tests(unittest.TestCase):
    def test_overlap(self):
        self.assertEqual(review_queue([dict(number=2,state="open",topics=["genesis"]),dict(number=1,state="open",topics=["genesis"])])[1]["related"],[1])
    def test_closed(self):
        self.assertEqual(review_queue([dict(number=1,state="closed")]),[])
    def test_duplicate(self):
        with self.assertRaises(ValueError): review_queue([dict(number=1,state="open"),dict(number=1,state="open")])
    def test_distinct(self):
        self.assertEqual(review_queue([dict(number=1,state="open",topics=["lean"]),dict(number=2,state="open",topics=["cpp"])])[1]["related"],[])
if __name__=="__main__": unittest.main()
