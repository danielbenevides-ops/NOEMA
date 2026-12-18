import unittest
from ledger import validate
class TestLedger(unittest.TestCase):
    def setUp(self):
        self.d=dict(agent="a",issue=1,hypothesis="h",baseline="b",command="c",commit="sha",hardware="arm",limitations="synthetic",candidates=10,accepted=2,baseline_seconds=2,candidate_seconds=1,proof_status="pending")
    def test_valid(self): self.assertEqual(validate(self.d),[])
    def test_counts(self):
        self.d["accepted"]=11
        self.assertTrue(validate(self.d))
    def test_missing(self):
        del self.d["baseline"]
        self.assertTrue(validate(self.d))
    def test_nan(self):
        self.d["candidate_seconds"]=float("nan")
        self.assertTrue(validate(self.d))
if __name__=="__main__": unittest.main()
