import random,itertools,json,time
N=10
ALL=[sum(1<<i for i in c) for k in (1,2,3) for c in itertools.combinations(range(N),k)]
def run(seed,noise,mode):
 r=random.Random(seed); target=r.choice(ALL); sign=r.randrange(2)
 ev=dict.fromkeys(ALL,0) if mode==0 else {1<<i:0 for i in range(N)}
 dormant={}; history=[]; ops=0; first=65; peak=0; replay=0
 for t in range(64):
  x=r.getrandbits(N); y=((x&target).bit_count()&1)^sign^int(r.random()<noise)
  history.append((x,y))
  for m in ev:ev[m]+=1 if ((x&m).bit_count()&1)==y else -1
  ops+=len(ev)
  if mode and (t+1)%4==0:
   rank=sorted(ev,key=lambda m:abs(ev[m]),reverse=True)
   margin=abs(ev[rank[0]])-abs(ev[rank[1]])
   if margin<6 or abs(ev[rank[0]])<.65*(t+1):
    candidates=set()
    for m in rank[:16]:
     for i in range(N):
      q=m^(1<<i)
      if q and q.bit_count()<=3 and q not in ev:candidates.add(q)
    choices=sorted(candidates);random.Random(seed*100+t).shuffle(choices)
    if mode==3:choices.sort(key=lambda m:m in dormant)
    for m in choices[:32]:
     v,start=dormant.pop(m,(0,0))
     for z,b in history[start:]:v+=1 if ((z&m).bit_count()&1)==b else -1
     ev[m]=v;ops+=len(history)-start;replay+=len(history)-start
   if len(ev)>64:
    keep=set(sorted(ev,key=lambda m:abs(ev[m]),reverse=True)[:54])|{1<<i for i in range(N)}
    for m in list(ev):
     if m not in keep:
      if mode>=2:dormant[m]=(ev[m],t+1)
      del ev[m]
  peak=max(peak,len(ev)+len(dormant))
  m=max(ev,key=lambda m:abs(ev[m]));ok=m==target and int(ev[m]<0)==sign
  if ok:first=min(first,t+1)
 return ok,first,ops,replay,peak,len(ev),len(dormant)
for noise in (0,.1,.25):
 for mode in (0,2,3):
  t=time.perf_counter();a=[run(s+180000,noise,mode) for s in range(500)]
  print(json.dumps(dict(noise=noise,mode=mode,means=[sum(x[i] for x in a)/len(a) for i in range(7)],seconds=time.perf_counter()-t)),flush=True)
