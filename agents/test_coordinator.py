import unittest
from coordinator import Coordinator
class Tests(unittest.TestCase):
    def setUp(self):
        self.c=Coordinator()
        self.a=[dict(id="a",available=True,skills=["x"]),dict(id="b",available=True,skills=["x"])]
        self.t=[dict(id=1,priority=2,skills=["x"]),dict(id=2,priority=1,skills=["x"],deps=[1])]
    def test_budget(self): self.assertEqual(self.c.dispatch(self.t,self.a,0),[])
    def test_no_duplicate(self):
        self.assertEqual(len(self.c.dispatch(self.t,self.a,1)),1)
        self.assertEqual(self.c.dispatch(self.t,self.a,1),[])
    def test_review_gate(self):
        a=self.c.dispatch(self.t,self.a,1)[0][1]
        r=dict(agent=a,issue=1,hypothesis="h",baseline="b",command="c",commit="sha",hardware="arm",limitations="synthetic",candidates=1,accepted=1,baseline_seconds=2,candidate_seconds=1,proof_status="passed")
        with self.assertRaises(ValueError): self.c.finish(r)
        self.c.finish(r,reviewed=True)
        self.assertEqual(self.c.dispatch(self.t,self.a,1)[0][0],2)
if __name__=="__main__": unittest.main()
