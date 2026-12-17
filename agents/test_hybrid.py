import unittest,random,time
from hybrid import hybrid
from optimal import optimal
from scheduler import schedule
class Tests(unittest.TestCase):
    def test_random(self):
        rng=random.Random(43)
        totals=[0,0,0]; times=[0.,0.,0.]
        for i in range(1000):
            a=[dict(id=str(j),available=True,skills=[k for k in range(5) if rng.random()<.6]) for j in range(5)]
            t=[dict(id=j,priority=rng.randint(1,10),skills=rng.sample(range(5),rng.randint(1,3))) for j in range(12)]
            p={x["id"]:x["priority"] for x in t}
            scores=[]
            for j,f in enumerate((schedule,optimal,hybrid)):
                start=time.perf_counter(); r=f(t,a,set()); times[j]+=time.perf_counter()-start
                score=sum(p[k] for k,_ in r); totals[j]+=score; scores.append(score)
            self.assertEqual(scores[1],scores[2])
        print(dict(totals=totals,times=times))
if __name__=="__main__": unittest.main()
