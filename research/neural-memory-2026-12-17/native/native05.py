import random,itertools,math,json
MASKS=[sum(1<<i for i in c) for k in (1,2,3) for c in itertools.combinations(range(8),k)]
def task(r,degree,noise,policy):
 target=r.choice([m for m in MASKS if m.bit_count()==degree]); sign=r.randrange(2)
 ev=[0]*len(MASKS); cost=0; first=64; correct=0
 for t in range(64):
  rank=sorted(range(len(ev)),key=lambda i:abs(ev[i]),reverse=True)
  margin=abs(ev[rank[0]])-abs(ev[rank[1]])
  active=policy==1 or (policy==2 and margin<4 and t<24)
  if active:
   candidates=[r.getrandbits(8) for _ in range(8)]
   def score(x):
    v=sum(((x&MASKS[i]).bit_count()&1)^int(ev[i]<0) for i in rank[:8])
    return min(v,8-v)
   x=max(candidates,key=score);cost+=64
  else:x=r.getrandbits(8)
  y=((x&target).bit_count()&1)^sign^int(r.random()<noise)
  for i,m in enumerate(MASKS):ev[i]+=1 if ((x&m).bit_count()&1)==y else -1
  cost+=len(ev)
  j=max(range(len(ev)),key=lambda i:abs(ev[i]))
  correct=int(MASKS[j]==target and int(ev[j]<0)==sign)
  if correct:first=min(first,t+1)
 return correct,first,cost
# Learn strategy utility from completed tasks, not hidden test targets.
def trial(seed,noise,mode):
 r=random.Random(seed); stats=[0.0]*3; counts=[0]*3; out=[]
 for ep in range(36):
  degree=1+ep%3
  if mode==3:
   p=ep%3 if ep<6 else max(range(3),key=lambda j:stats[j]/counts[j]+.12*math.sqrt(math.log(ep+1)/counts[j]))
  else:p=mode
  # independent environment seeds for each task
  ok,first,cost=task(random.Random(seed*100+ep),degree,noise,p)
  # evaluator feedback is exact success, explicitly privileged training signal
  reward=ok-.00003*cost
  if ep<24:
   stats[p]+=reward;counts[p]+=1
  else:out.append((ok,first,cost,p))
 return out
for noise in (0,.1,.25):
 for mode in range(4):
  rows=[x for seed in range(60) for x in trial(seed+1500,noise,mode)]
  n=len(rows)
  print(json.dumps(dict(noise=noise,mode=mode,success=sum(x[0] for x in rows)/n,first_correct=sum(x[1] for x in rows)/n,ops=sum(x[2] for x in rows)/n,choices=[sum(x[3]==j for x in rows) for j in range(3)])),flush=True)
