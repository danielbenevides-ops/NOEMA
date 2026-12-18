import unittest
from scheduler import schedule
class Test(unittest.TestCase):
    def setUp(self):
        self.a=[dict(id="a",available=True,skills=["lean","cpp"]),dict(id="b",available=True,skills=["cpp"])]
        self.t=[dict(id=1,priority=2,skills=["cpp"]),dict(id=2,priority=1,skills=["lean"],deps=[1])]
    def test_dependency(self): self.assertEqual(schedule(self.t,self.a,set()),[(1,"b")])
    def test_completed(self): self.assertEqual(schedule(self.t,self.a,{1}),[(2,"a")])
    def test_claimed(self):
        self.t[0]["claimed"]=True
        self.assertEqual(schedule(self.t,self.a,set()),[])
    def test_unavailable(self):
        self.a[1]["available"]=False
        self.assertEqual(schedule(self.t,self.a,set()),[(1,"a")])
    def test_no_double_booking(self):
        self.t.append(dict(id=3,priority=0,skills=["cpp"]))
        self.t.append(dict(id=4,priority=0,skills=["cpp"]))
        self.assertEqual(len(schedule(self.t,self.a,set())),2)
if __name__=="__main__": unittest.main()
