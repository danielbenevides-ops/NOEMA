import random,time,unittest
from matching import matching
from optimal import optimal
class Tests(unittest.TestCase):
    def test_comparison(self):
        rng=random.Random(44); times=[0.,0.]; total=0
        for i in range(1000):
            a=[dict(id=str(j),available=True,skills=[k for k in range(5) if rng.random()<.6]) for j in range(5)]
            t=[dict(id=j,priority=rng.randint(1,10),skills=rng.sample(range(5),rng.randint(1,3))) for j in range(12)]
            p={x["id"]:x["priority"] for x in t}; scores=[]
            for j,f in enumerate((optimal,matching)):
                start=time.perf_counter(); r=f(t,a,set()); times[j]+=time.perf_counter()-start
                self.assertEqual(len(r),len(set(x[1] for x in r)))
                scores.append(sum(p[k] for k,_ in r))
            self.assertEqual(*scores); total+=scores[0]
        print(dict(total=total,exact_s=times[0],matching_s=times[1]))
    def test_large(self):
        a=[dict(id=str(j),available=True,skills=[j%20]) for j in range(200)]
        t=[dict(id=j,priority=j+1,skills=[j%20]) for j in range(1000)]
        start=time.perf_counter(); r=matching(t,a,set()); elapsed=time.perf_counter()-start
        self.assertEqual(len(r),200); self.assertEqual(sum(k+1 for k,_ in r),sum(range(801,1001)))
        print(dict(agents=200,tasks=1000,seconds=elapsed))
if __name__=="__main__": unittest.main()
