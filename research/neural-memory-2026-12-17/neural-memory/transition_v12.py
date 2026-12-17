MIG=280.42449999999997
import random, statistics
# Cost model in ns-equivalent units; not measured energy or hardware latency.
def run(seed,period,policy):
 r=random.Random(seed); packed=policy=="packed"; switches=0; cost=0; excess=0; streak=0; last=None; belief=.5; credit=0
 for i in range(12000):
  low=((i//period)%2==0)
  if r.random()<.10: low=not low
  if low==last: streak+=1
  else: streak=1;last=low
  # soft budget penalty: 0.1 ns-equivalent per byte above target
  budget=700 if low else 850
  desired=low
  if policy=='instant': change=desired!=packed
  elif policy=='cost': change=desired!=packed and streak*(10.8 if low else 1.0)>=MIG
  elif policy=='integrator':
   belief=.90*belief+.10*low
   advantage=(14.58+10.8*belief)-15.57
   credit=max(0,credit+(advantage if not packed else -advantage))
   change=credit>=MIG
   desired=not packed
   if change: credit=0
  else: change=False
  if change: packed=desired;switches+=1;cost+=MIG
  size=680 if packed else 808
  excess+=size>budget
  cost+=(15.57 if packed else 14.58)+max(0,size-budget)*.1
 return cost/12000,switches,excess/12000
for period in (8,32,128,1000):
 for p in ('instant','cost','fixed','integrator','packed'):
  rows=[run(s,period,p) for s in range(100)]
  print(period,p,*(round(statistics.mean(x[j] for x in rows),5) for j in range(3)))
