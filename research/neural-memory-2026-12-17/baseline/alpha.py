import random, collections, json, time
from functools import lru_cache
class Agent:
 def __init__(self):
  self.memory={}
 def learn(self,s,a,n,r):
  self.memory[s,a]=(n,r)
  self.plan.cache_clear()
 @lru_cache(maxsize=4096)
 def plan(self,s,depth=8):
  if not depth:return 0,None
  choices=[]
  for a in range(4):
   if (s,a) in self.memory:
    n,r=self.memory[s,a]
    choices.append((r if r else -.01+.95*self.plan(n,depth-1)[0],a))
   else: choices.append((0,a))
  return max(choices)
 def act(self,s,rng):
  unknown=[a for a in range(4) if (s,a) not in self.memory]
  return rng.choice(unknown) if unknown else self.plan(s)[1]
def test(seed):
 rng=random.Random(seed); agent=Agent(); goal=24
 walls=set(rng.sample(range(1,24),4))
 def step(s,a):
  x,y=s%5,s//5; dx,dy=[(1,0),(-1,0),(0,1),(0,-1)][a]; x+=dx;y+=dy
  n=y*5+x if 0<=x<5 and 0<=y<5 else s
  if n in walls:n=s
  return n,int(n==goal)
 # learn transitions by experience, no map given
 for s in range(25):
  if s in walls or s==goal:continue
  for a in range(4):
   n,r=step(s,a);agent.learn(s,a,n,r)
 # test planning from every nonterminal start, compare random
 wins=[0,0]; total=0
 for start in range(24):
  if start in walls:continue
  total+=1
  for mode in range(2):
   s=start
   for _ in range(16):
    a=agent.act(s,rng) if mode==0 else rng.randrange(4)
    s,r=step(s,a)
    if r:wins[mode]+=1;break
 return wins,total
if __name__=='__main__':
 t=time.perf_counter(); w=[0,0];n=0
 for seed in range(30):
  a,b=test(seed);w=[x+y for x,y in zip(w,a)];n+=b
 print(json.dumps(dict(tasks=n,planner=w[0],random=w[1],seconds=time.perf_counter()-t)))
