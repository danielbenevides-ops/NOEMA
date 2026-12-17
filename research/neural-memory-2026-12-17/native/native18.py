import random,collections,json
def run(seed,mode):
 r=random.Random(seed); n=16; actions=4
 world=[r.sample(range(n),n) for _ in range(actions)]
 # Learn transition model exclusively through interactions.
 memory={}; visits=collections.Counter(); results=[]
 for ep in range(60):
  s,g=r.sample(range(n),2); success=False
  for t in range(24):
   if s==g:success=True;break
   a=None
   if mode:
    q=collections.deque([(s,None)]); seen={s}
    while q:
     x,first=q.popleft()
     if x==g:a=first;break
     for b in range(actions):
      y=memory.get((x,b))
      if y is not None and y not in seen:
       seen.add(y);q.append((y,b if first is None else first))
    if a is None:
     a=min(range(actions),key=lambda b:(visits[s,b],r.random()))
   else:a=r.randrange(actions)
   y=world[a][s];memory[s,a]=y;visits[s,a]+=1;s=y
  results.append((success or s==g,t+1))
 return results,len(memory)
for mode in (0,1):
 a=[run(310000+s,mode) for s in range(500)]
 print(json.dumps(dict(mode=mode,success=[sum(v[0] for x,_ in a for v in x[k:k+10])/5000 for k in (0,10,20,50)],steps=[sum(v[1] for x,_ in a for v in x[k:k+10])/5000 for k in (0,10,20,50)],memory=sum(m for _,m in a)/500)))
