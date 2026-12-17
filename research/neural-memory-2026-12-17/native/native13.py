import random,itertools,json
def run(seed,noise,mode):
 r=random.Random(seed); n=8
 truth=[r.sample(range(n),n) for _ in range(4)]
 learned=[]
 for p in truth:
  counts=[[0]*n for _ in range(n)]
  for x in range(n):
   for _ in range(9):
    y=r.randrange(n) if r.random()<noise else p[x];counts[x][y]+=1
  learned.append([max(range(n),key=lambda y:counts[x][y]) for x in range(n)])
 def apply(path,x,lib):
  for k in path:x=lib[k][x]
  return x
 target=[apply([0],x,truth) for x in range(n)]
 path=[r.randrange(4) for _ in range(3)]
 target=[apply(path,x,truth) for x in range(n)]
 order=r.sample(range(n),n)
 candidates=list(dict.fromkeys(tuple(apply(p,x,learned) for x in range(n)) for d in range(1,4) for p in itertools.product(range(4),repeat=d)))
 scores=[0]*len(candidates);active=list(range(len(candidates)));seen=set();ops=0;curve=[];revivals=0
 for t,x in enumerate(order):
  y=r.randrange(n) if r.random()<noise else target[x];seen.add(x)
  if mode==0:
   for j,p in enumerate(candidates):scores[j]+=p[x]==y
   ops+=len(candidates)
  else:
   history.append((x,y))
   for j in active:scores[j]+=candidates[j][x]==y
   ops+=len(active)
   if t%2==1:
    # Re-evaluate dormant hypotheses against all evidence; account for replay.
    dormant=set(range(len(candidates)))-set(active)
    for j in dormant:scores[j]=sum(candidates[j][z]==b for z,b in history)
    ops+=len(dormant)*len(history);revivals+=len(dormant)
    active=list(range(len(candidates)))
   best=max(scores[j] for j in active)
   active=[j for j in active if scores[j]>=best-(0 if mode==1 else 1)]
  j=max(active,key=lambda j:scores[j])
  unseen=set(range(n))-seen
  if unseen:curve.append(sum(candidates[j][z]==target[z] for z in unseen)/len(unseen))
 return curve,ops,revivals
# independent history per task
for noise in (0,.1,.25):
 for mode in range(3):
  rows=[]
  for s in range(1000):
   history=[];rows.append(run(s+240000,noise,mode))
  print(json.dumps(dict(noise=noise,mode=mode,accuracy=[sum(x[0][i] for x in rows)/len(rows) for i in (1,3,5)],ops=sum(x[1] for x in rows)/len(rows),replayed_candidates=sum(x[2] for x in rows)/len(rows))))
