import random, math, json
# Local evidence units: each input bit can activate a predictive circuit.
# Signed saturating evidence, conditional activation, uncertainty-driven sampling.
def run(seed,active,noise):
 r=random.Random(seed); target=r.randrange(16); polarity=r.randrange(2)
 pool=[r.getrandbits(16) for _ in range(256)]
 test=[r.getrandbits(16) for _ in range(256)]
 w=[[0,0] for _ in range(16)]; seen=0; curve=[]; abst=0; wrong=0
 def predict(x):
  scores=[(abs(a-b),i) for i,(a,b) in enumerate(w)]
  strength,i=max(scores); a,b=w[i]
  return ((x>>i)&1)^int(a>b),strength
 for t in range(32):
  if active:
   # choose stimulus splitting the currently plausible local circuits
   best=max(abs(a-b) for a,b in w)
   candidates=[i for i,(a,b) in enumerate(w) if abs(a-b)>=best-2]
   def score(x):
    votes=sum(((x>>i)&1)^int(w[i][0]>w[i][1]) for i in candidates)
    return min(votes,len(candidates)-votes)
   x=max(pool[:16],key=score);pool.remove(x)
  else:x=pool.pop(0)
  y=((x>>target)&1)^polarity^int(r.random()<noise)
  for i in range(16):
   k=int(((x>>i)&1)==y);w[i][k]=min(255,w[i][k]+1)
  curve.append(sum(predict(x)[0]==(((x>>target)&1)^polarity) for x in test)/len(test))
  for z in test:
   p,c=predict(z)
   if c<6:abst+=1
   elif p!=(((z>>target)&1)^polarity):wrong+=1
 return curve,abst,wrong
for noise in (0,.1,.25):
 for active in (False,True):
  sums=[0]*32;ab=wr=0
  for seed in range(200):
   c,a,w=run(seed+120000,active,noise);sums=[x+y for x,y in zip(sums,c)];ab+=a;wr+=w
  print(json.dumps(dict(noise=noise,active=active,accuracy=[round(sums[i]/200,4) for i in (0,3,7,15,31)],coverage=1-ab/(200*32*256),selective_error=wr/max(1,200*32*256-ab))))
