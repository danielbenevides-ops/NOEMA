import random,itertools,json
# Learn reusable binary operators from labelled tasks, then compose them on new tasks.
OPS=range(16)
def apply(op,a,b):return (op>>(2*a+b))&1
def run(seed,noise,transfer):
 r=random.Random(seed); library=r.sample(list(OPS),3)
 counts=[0]*16
 for _ in range(18):
  op=r.choice(library); ev=[0]*16
  for a,b in itertools.product(range(2),repeat=2):
   for _ in range(5):
    y=apply(op,a,b)^int(r.random()<noise)
    for j in OPS:ev[j]+=apply(j,a,b)==y
  counts[max(OPS,key=lambda j:ev[j])]+=1
 prior=sorted(OPS,key=lambda j:-counts[j])[:3]
 candidates=list(itertools.product(prior if transfer else OPS,repeat=2))
 target=tuple(r.choice(library) for _ in range(2))
 def f(pair,x):return apply(pair[1],apply(pair[0],x[0],x[1]),x[2])
 xs=list(itertools.product(range(2),repeat=3)); evidence=[0]*len(candidates); ops=0; curve=[]
 for t in range(16):
  x=r.choice(xs); y=f(target,x)^int(r.random()<noise)
  for i,p in enumerate(candidates):evidence[i]+=f(p,x)==y
  ops+=len(candidates)
  p=candidates[max(range(len(candidates)),key=lambda i:evidence[i])]
  curve.append(sum(f(p,z)==f(target,z) for z in xs)/8)
 return curve,ops,int(set(prior)==set(library))
for noise in (0,.1,.25):
 for transfer in (False,True):
  a=[run(s+200000,noise,transfer) for s in range(1000)]
  print(json.dumps(dict(noise=noise,transfer=transfer,accuracy=[sum(x[0][i] for x in a)/len(a) for i in (1,3,7,15)],ops=sum(x[1] for x in a)/len(a),library_recovery=sum(x[2] for x in a)/len(a))))
