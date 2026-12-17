import random,json,itertools
# Shared hypothesis engine: same feature grammar and update for all families.
def features(x):
 a,b,c=x
 return (a==b,b==c,a==c,a<b,b<c,a<c,a%2==0,b%2==0,c%2==0)
H=[(i,) for i in range(9)]+list(itertools.combinations(range(9),2))
def vector(x):
 f=features(x)
 return [sum(f[i] for i in h)%2 for h in H]
def run(seed,family,noise,mode):
 r=random.Random(seed)
 # Evaluator-only family definitions, never passed to learner.
 idx=r.choice([0,1,2] if family==0 else [3,4,5] if family==1 else [6,7,8] if family==2 else list(range(9,len(H))))
 sign=r.randrange(2)
 def sample():return tuple(r.randrange(8) for _ in range(3))
 def label(v):return v[idx]^sign
 test=[vector(sample()) for _ in range(64)]
 ev=[0]*len(H);out=[];ops=0
 for t in range(33):
  if t in (0,4,8,16,32):
   j=max(range(len(H)),key=lambda j:abs(ev[j])-(len(H[j])-1 if mode else 0))
   out.append(sum((v[j]^int(ev[j]<0))==label(v) for v in test)/64)
  if t==32:break
  v=vector(sample());y=label(v)^int(r.random()<noise)
  for j,z in enumerate(v):ev[j]+=1 if z==y else -1;ops+=1
 return out,ops
for noise in (0,.1,.25):
 for family in range(4):
  for mode in (0,1):
   a=[run(330000+s,family,noise,mode) for s in range(500)]
   print(json.dumps(dict(noise=noise,family=family,mode=mode,accuracy=[sum(x[0][i] for x in a)/500 for i in range(5)],ops=a[0][1])))
