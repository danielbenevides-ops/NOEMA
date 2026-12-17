import random,itertools,json
# Structural evolution of a bounded graph of Boolean features.
def task(seed,graph):
 r=random.Random(seed); target=r.choice(list(itertools.combinations(range(6),2))); sign=r.randrange(2)
 def feat(x):return [((x&m).bit_count()%2) for m in graph]
 ev=[0]*len(graph)
 for _ in range(24):
  x=r.randrange(64); y=((x&((1<<target[0])|(1<<target[1]))).bit_count()%2)^sign^int(r.random()<.1)
  for j,z in enumerate(feat(x)):ev[j]+=1 if z==y else -1
 j=max(range(len(graph)),key=lambda j:abs(ev[j]))
 return int(graph[j]==((1<<target[0])|(1<<target[1])) and int(ev[j]<0)==sign)
def evaluate(g,seeds):return sum(task(s,g) for s in seeds)/len(seeds)
base=tuple(1<<i for i in range(6));g=base
for epoch in range(8):
 r=random.Random(380000+epoch)
 proposals=[g]
 for _ in range(12):
  a,b=r.sample(g,2);m=a^b
  if m and m not in g and len(g)<24:proposals.append(tuple(sorted(g+(m,))))
  if len(g)>6:
   q=r.choice([x for x in g if x not in base]);proposals.append(tuple(x for x in g if x!=q))
 train=range(390000+epoch*120,390120+epoch*120)
 valid=range(400000+epoch*240,400240+epoch*240)
 score=lambda q:evaluate(q,train)-.002*len(q)
 p=max(proposals,key=score);a=evaluate(g,valid);b=evaluate(p,valid)
 accepted=p!=g and b>=a and b-.002*len(p)>a-.002*len(g)
 if accepted:g=p
 print(json.dumps(dict(epoch=epoch,accepted=accepted,size=len(g),old=a,new=b,graph=g)),flush=True)
for name,q in [('initial',base),('evolved',g),('full',tuple(sorted(base+tuple((1<<i)|(1<<j) for i,j in itertools.combinations(range(6),2)))))]:
 print(json.dumps(dict(name=name,size=len(q),accuracy=evaluate(q,range(410000,412000)),updates=24*len(q))))
