import random,json,math
# Two observationally equivalent causal structures: A causes B or B causes A.
# A third variable C is an effect of B in both structures.
def run(seed,noise,mode):
 r=random.Random(seed); direction=r.randrange(2); evidence=0; queries=0; first=33; correct=0; accepted=errors=0
 for t in range(32):
  intervene=mode==1 or (mode==2 and abs(evidence)<5)
  a=r.randrange(2); b=a
  if intervene:
   queries+=1; node=r.randrange(2); value=r.randrange(2)
   if node==0:
    a=value
    if direction==0:b=a
   else:
    b=value
    if direction==1:a=b
   # Only interventions where downstream follows versus stays independent are informative.
   other=b if node==0 else a
   other^=int(r.random()<noise)
   # likelihood ratio for observed equality: causal propagation vs independent bit
   match=other==value
   p=1-noise
   ll=math.log(max(1e-6,p)/.5) if match else math.log(max(1e-6,1-p)/.5)
   evidence+=ll if node==0 else -ll
  guess=int(evidence<0)
  correct+=guess==direction
  if guess==direction:first=min(first,t+1)
  if abs(evidence)>=5:accepted+=1;errors+=guess!=direction
 # Predict both possible interventions on A, with B and C as outputs in expectation.
 return int(guess==direction),queries,first,accepted,errors,correct/32
for noise in (0,.1,.25):
 for mode in range(3):
  rows=[run(190000+s,noise,mode) for s in range(2000)]
  n=len(rows); a=sum(x[3] for x in rows)
  print(json.dumps(dict(noise=noise,mode=mode,accuracy=sum(x[0] for x in rows)/n,interventions=sum(x[1] for x in rows)/n,coverage=a/(n*32),selective_error=sum(x[4] for x in rows)/max(1,a),online_accuracy=sum(x[5] for x in rows)/n)))
