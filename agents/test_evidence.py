import unittest
from evidence import assess
class Tests(unittest.TestCase):
    def test_mixed(self): self.assertEqual(assess([dict(id=1,ratios=[1.4,.89])])[0]["decision"],"reject_universal")
    def test_positive(self): self.assertEqual(assess([dict(id=1,ratios=[1.1,1.2])])[0]["decision"],"review")
    def test_empty(self):
        with self.assertRaises(ValueError): assess([dict(id=1,ratios=[])])
if __name__=="__main__": unittest.main()
