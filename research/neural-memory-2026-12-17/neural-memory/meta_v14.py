import random,statistics
M=280.4245
def run(seed,period,noise):
 r=random.Random(seed); modes=['packed','instant','integrator']; states=[True]*3; credit=0.; belief=.5
 totals=[0.]*4; block=[0.]*3; scores=[0.]*3; selected=0; actual=True; changes=0
 for i in range(24000):
  low=(i//period)%2==0
  if r.random()<noise:low=not low
  belief=.98*belief+.02*low
  adv=14.58+10.8*belief-15.57
  credit=max(0,credit+(adv if not states[2] else -adv))
  desired=[True,low,not states[2] if credit>=M else states[2]]
  if desired[2]!=states[2]:credit=0
  for j in range(3):
   c=(15.57 if desired[j] else 14.58+10.8*low)+M*(desired[j]!=states[j])
   totals[j]+=c;block[j]+=c;states[j]=desired[j]
  target=states[selected]
  totals[3]+=(15.57 if target else 14.58+10.8*low)+M*(target!=actual)
  changes+=target!=actual;actual=target
  if (i+1)%512==0:
   scores=[.8*s+.2*b/512 for s,b in zip(scores,block)]
   selected=min(range(3),key=lambda j:scores[j]+(.05 if j!=selected else 0))
   block=[0.]*3
 return [x/24000 for x in totals]+[changes]
for noise in (0,.01,.1):
 for period in (128,1000,4000):
  rows=[run(s+30000,period,noise) for s in range(50)]
  print(noise,period,*[round(statistics.mean(x[j] for x in rows),6) for j in range(5)])
