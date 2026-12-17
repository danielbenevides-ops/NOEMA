import random,json,itertools
# Learn primitive transformations from examples; infer unseen compositions from partial demonstrations.
def run(seed,noise,mode):
 r=random.Random(seed); n=8
 truth=[r.sample(range(n),n) for _ in range(4)]
 learned=[]
 for p in truth:
  counts=[[0]*n for _ in range(n)]
  for x in range(n):
   for _ in range(9):
    y=r.randrange(n) if r.random()<noise else p[x]
    counts[x][y]+=1
  learned.append([max(range(n),key=lambda y:counts[x][y]) for x in range(n)])
 path=[r.randrange(4) for _ in range(3)]
 def apply(lib,path,x):
  for k in path:x=lib[k][x]
  return x
 target=[apply(truth,path,x) for x in range(n)]
 order=r.sample(range(n),n)
 candidates=[tuple(p) for d in range(1,4) for p in itertools.product(range(4),repeat=d)]
 predictions=[tuple(apply(learned,p,x) for x in range(n)) for p in candidates]
 predictions=list(dict.fromkeys(predictions))
 scores=[0]*len(predictions); seen={}; curve=[]; ops=0
 for x in order:
  y=r.randrange(n) if r.random()<noise else target[x]
  seen[x]=y
  if mode:
   for j,p in enumerate(predictions):scores[j]+=p[x]==y
   ops+=len(predictions)
   best=predictions[max(range(len(scores)),key=scores.__getitem__)]
  else:best=[seen.get(z,z) for z in range(n)]
  unseen=[z for z in range(n) if z not in seen]
  if unseen:curve.append(sum(best[z]==target[z] for z in unseen)/len(unseen))
 return curve,ops,len(predictions),int(tuple(target) in predictions)
for noise in (0,.1,.25):
 for mode in (0,1):
  a=[run(s+230000,noise,mode) for s in range(1000)]
  print(json.dumps(dict(noise=noise,mode=mode,unseen_accuracy=[sum(x[0][i] for x in a)/len(a) for i in (0,1,3,5)],ops=sum(x[1] for x in a)/len(a),candidate_mean=sum(x[2] for x in a)/len(a),target_available=sum(x[3] for x in a)/len(a))))
