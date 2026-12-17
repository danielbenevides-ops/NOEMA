import random,json,collections
def run(seed,mode,noise):
 r=random.Random(seed); n=24; k=6
 groups=[i//4 for i in range(n)];r.shuffle(groups)
 # Hidden equivalence classes: each action maps to a destination class.
 rules=[r.sample(range(k),k) for _ in range(3)]
 members=[[i for i in range(n) if groups[i]==g] for g in range(k)]
 def obs(s,a):
  g=rules[a][groups[s]]
  return r.choice(members[g]) if r.random()>=noise else r.randrange(n)
 counts=[[collections.Counter() for a in range(3)] for s in range(n)]
 for s in range(n):
  for a in range(3):
   for _ in range(12):counts[s][a][obs(s,a)]+=1
 def dist(s,t):
  return sum(sum(abs(counts[s][a][j]-counts[t][a][j]) for j in range(n)) for a in range(3))/72
 clusters=[[s] for s in range(n)]
 if mode:
  while True:
   d,i,j=min((sum(dist(s,t) for s in x for t in y)/(len(x)*len(y)),i,j) for i,x in enumerate(clusters) for j,y in enumerate(clusters) if i<j) if len(clusters)>1 else (1,0,0)
   if d>.48:break
   clusters[i]+=clusters.pop(j)
 mapping={s:i for i,c in enumerate(clusters) for s in c}
 # Fresh observations for transition learning; evaluate on unseen samples.
 mem=collections.defaultdict(collections.Counter)
 for s in range(n):
  for a in range(3):
   for _ in range(2):mem[mapping[s],a][mapping[obs(s,a)]]+=1
 correct=total=0
 for s in range(n):
  for a in range(3):
   pred=mem[mapping[s],a].most_common(1)[0][0]
   for _ in range(10):
    y=obs(s,a);correct+=pred==mapping[y];total+=1
 # Evaluate recovery of hidden classes independently of prediction granularity.
 tp=fp=fn=0
 for s in range(n):
  for t in range(s):
   a=groups[s]==groups[t];b=mapping[s]==mapping[t]
   tp+=a and b;fp+=not a and b;fn+=a and not b
 return len(clusters),correct/total,2*tp/max(1,2*tp+fp+fn),len(mem)
for noise in (0,.1,.25):
 for mode in (0,1):
  a=[run(440000+s,mode,noise) for s in range(100)]
  print(json.dumps(dict(noise=noise,mode=mode,clusters=sum(x[0] for x in a)/100,prediction=sum(x[1] for x in a)/100,f1=sum(x[2] for x in a)/100,memory=sum(x[3] for x in a)/100)),flush=True)
