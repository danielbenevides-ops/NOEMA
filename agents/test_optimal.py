import unittest,random,time
from optimal import optimal
from scheduler import schedule
class Tests(unittest.TestCase):
    def test_counterexample(self):
        a=[dict(id="a",available=True,skills=["x","y"]),dict(id="b",available=True,skills=["x","z"])]
        t=[dict(id=1,priority=10,skills=["x"]),dict(id=2,priority=9,skills=["y"])]
        self.assertEqual(len(schedule(t,a,set())),1)
        self.assertEqual(len(optimal(t,a,set())),2)
    def test_blocked(self):
        self.assertEqual(optimal([dict(id=1,priority=1,skills=[],deps=[2])],[dict(id="a",available=True,skills=[])],set()),[])
def bench():
    rng=random.Random(42); wins=ties=loss=0; g=o=0; tg=to=0
    for i in range(1000):
        a=[dict(id=str(j),available=True,skills=[k for k in range(5) if rng.random()<.6]) for j in range(5)]
        t=[dict(id=j,priority=rng.randint(1,10),skills=rng.sample(range(5),rng.randint(1,3))) for j in range(12)]
        p={x["id"]:x["priority"] for x in t}
        start=time.perf_counter(); x=schedule(t,a,set()); tg+=time.perf_counter()-start
        start=time.perf_counter(); y=optimal(t,a,set()); to+=time.perf_counter()-start
        u=sum(p[k] for k,_ in x); v=sum(p[k] for k,_ in y); g+=u; o+=v
        wins+=v>u; ties+=v==u; loss+=v<u
    print(dict(wins=wins,ties=ties,loss=loss,greedy=g,optimal=o,greedy_s=tg,optimal_s=to))
if __name__=="__main__":
    unittest.main(exit=False)
    bench()
