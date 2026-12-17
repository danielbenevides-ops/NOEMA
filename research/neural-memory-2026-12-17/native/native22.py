import random,json,math
# Bounded policy evolution: tune stopping threshold and active-query budget.
def task(seed,policy):
 r=random.Random(seed); target=r.randrange(1,32); sign=r.randrange(2);noise=r.choice((0,.1,.25))
 threshold,budget=policy; ev=[0]*31; ops=0
 for t in range(1,65):
  rank=sorted(range(31),key=lambda i:-abs(ev[i]))
  pool=[r.randrange(32) for _ in range(budget if t<=16 else 1)]
  def split(x):
   k=sum(((x&(i+1)).bit_count()%2)^int(ev[i]<0) for i in rank[:8]);return min(k,8-k)
  x=max(pool,key=split) if len(pool)>1 else pool[0]
  ops+=8*len(pool) if len(pool)>1 else 0
  y=((x&target).bit_count()%2)^sign^int(r.random()<noise)
  for i in range(31):ev[i]+=1 if ((x&(i+1)).bit_count()%2)==y else -1
  ops+=31
  rank=sorted(range(31),key=lambda i:-abs(ev[i]))
  if abs(ev[rank[0]])-abs(ev[rank[1]])>=threshold:break
 i=rank[0];return int(i+1==target and int(ev[i]<0)==sign),t,ops
def evaluate(p,seeds):
 a=[task(s,p) for s in seeds];n=len(a)
 return tuple(sum(x[i] for x in a)/n for i in range(3))
def score(a):return a[0]-.001*a[1]-.00001*a[2]
p=(6,1);base=p
for g in range(6):
 train=range(350000+g*200,350200+g*200)
 valid=range(360000+g*300,360300+g*300)
 candidates=set([(p[0],p[1]),(max(2,p[0]-2),p[1]),(min(20,p[0]+2),p[1]),(p[0],max(1,p[1]-1)),(p[0],min(8,p[1]+1))])
 q=max(sorted(candidates),key=lambda q:score(evaluate(q,train)))
 a,b=evaluate(p,valid),evaluate(q,valid)
 accepted=q!=p and b[0]>=a[0] and score(b)>score(a)
 if accepted:p=q
 print(json.dumps(dict(generation=g,proposal=q,accepted=accepted,policy=p,incumbent=a,candidate=b)),flush=True)
for name,q in [('baseline',base),('evolved',p)]:
 print(json.dumps(dict(name=name,policy=q,holdout=evaluate(q,range(370000,372000)))),flush=True)
