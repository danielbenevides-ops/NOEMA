import random, collections, time
def trial(seed,mode):
 rng=random.Random(seed); policy=random.Random(seed+10000)
 walls=set(rng.sample(range(1,24),4)); memory={}; wins=[]
 def step(s,a):
  x,y=s%5,s//5;dx,dy=((1,0),(-1,0),(0,1),(0,-1))[a];x+=dx;y+=dy
  n=y*5+x if 0<=x<5 and 0<=y<5 else s
  return s if n in walls else n
 def act(s):
  if mode==0:return policy.randrange(4)
  q=collections.deque([(s,None)]);seen={s};frontier=None
  while q:
   u,first=q.popleft()
   for a in range(4):
    f=a if first is None else first
    if (u,a) not in memory:
     if frontier is None:frontier=f
     continue
    v=memory[u,a]
    if v==24:return f
    if v not in seen:seen.add(v);q.append((v,f))
  return frontier if frontier is not None else policy.randrange(4)
 for ep in range(30):
  s=rng.choice([i for i in range(24) if i not in walls]); win=0
  for t in range(32):
   a=act(s);n=step(s,a);memory[s,a]=n;s=n
   if s==24:win=1;break
  wins.append(win)
 return wins,len(memory)
for mode in (0,1):
 sums=[0]*30;mem=0;t=time.perf_counter()
 for seed in range(200):
  w,m=trial(seed,mode);sums=[a+b for a,b in zip(sums,w)];mem+=m
 print(mode,[round(sum(sums[i:i+5])/1000,4) for i in range(0,30,5)],'memory',mem/200,'seconds',time.perf_counter()-t)
