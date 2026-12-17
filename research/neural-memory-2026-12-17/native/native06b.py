import random,itertools,json
N=10
ALL=[sum(1<<i for i in c) for k in (1,2,3) for c in itertools.combinations(range(N),k)]
def run(seed,noise,mode):
 r=random.Random(seed); target=r.choice(ALL); sign=r.randrange(2)
 ev={1<<i:0 for i in range(N)} if mode else dict.fromkeys(ALL,0)
 history=[]; ops=0; peak=len(ev); first=65
 for t in range(64):
  x=r.getrandbits(N); y=((x&target).bit_count()&1)^sign^int(r.random()<noise)
  history.append((x,y))
  for m in ev:ev[m]+=1 if ((x&m).bit_count()&1)==y else -1
  ops+=len(ev)
  if mode and (t+1)%4==0:
   rank=sorted(ev,key=lambda m:abs(ev[m]),reverse=True)
   margin=abs(ev[rank[0]])-abs(ev[rank[1]])
   if margin<6 or abs(ev[rank[0]]) < .65*(t+1):
    # grow via composition; random exploration prevents unary bottleneck
    candidates=set()
    for m in rank[:16]:
     for i in range(N):
      q=m^(1<<i)
      if q and q.bit_count()<=3 and q not in ev:candidates.add(q)
    choices=sorted(candidates); rr=random.Random(seed*100+t);rr.shuffle(choices)
    for m in choices[:32]:
     ev[m]=sum(1 if ((z&m).bit_count()&1)==v else -1 for z,v in history);ops+=len(history)
   if mode==2 and len(ev)>64:
    keep=sorted(ev,key=lambda m:abs(ev[m]),reverse=True)[:54]
    ev={m:ev[m] for m in set(keep)|{1<<i for i in range(N)}}
  peak=max(peak,len(ev)); m=max(ev,key=lambda m:abs(ev[m]))
  ok=m==target and int(ev[m]<0)==sign
  if ok:first=min(first,t+1)
 return ok,first,ops,peak,len(ev)
for noise in (0,.1,.25):
 for mode in range(3):
  a=[run(s+160000,noise,mode) for s in range(400)]
  print(json.dumps(dict(noise=noise,mode=mode,success=sum(x[0] for x in a)/len(a),first=sum(x[1] for x in a)/len(a),ops=sum(x[2] for x in a)/len(a),peak=sum(x[3] for x in a)/len(a),final=sum(x[4] for x in a)/len(a))),flush=True)
