import random,statistics
MIG=280.4245
def run(seed,period,noise,policy):
 r=random.Random(seed); packed=True; switches=0; cost=0.; excess=0; belief=.5; credit=0.
 for i in range(12000):
  low=(i//period)%2==0
  if r.random()<noise:low=not low
  belief=.98*belief+.02*low
  advantage=14.58+10.8*belief-15.57
  if policy=='adaptive':
   credit=max(0.,credit+(advantage if not packed else -advantage))
   if credit>=MIG:packed=not packed;switches+=1;cost+=MIG;credit=0.
  elif policy=='instant' and packed!=low:packed=low;switches+=1;cost+=MIG
  elif policy=='gated':
   # Compact by default; only switch after sustained evidence of low pressure.
   credit=max(0.,credit+(advantage if not packed else -advantage))
   threshold=MIG if not packed else 2*MIG
   if credit>=threshold:packed=not packed;switches+=1;cost+=MIG;credit=0.
  size=680 if packed else 808
  budget=700 if low else 850
  excess+=size>budget
  cost+=(15.57 if packed else 14.58)+max(0,size-budget)*.1
 return cost/12000,switches,excess/12000
for noise in (0,.01,.10):
 for period in (128,1000,4000):
  for p in ('packed','adaptive','gated','instant'):
   rows=[run(s+10000,period,noise,p) for s in range(50)]
   print(noise,period,p,*(round(statistics.mean(x[j] for x in rows),6) for j in range(3)))
