import random,json
# Transfer a learned relational law across different surface encodings.
def run(seed,noise,mode,changed):
 r=random.Random(seed)
 # six possible laws on three pairwise equality relations, plus negations
 laws=[(i,s) for i in range(3) for s in range(2)]
 target=r.choice(laws)
 def features(x):return [int(x[0]==x[1]),int(x[1]==x[2]),int(x[0]==x[2])]
 def predict(h,x):return features(x)[h[0]]^h[1]
 def sample(domain):
  x=[r.randrange(3) for _ in range(3)]
  return tuple(domain[i] for i in x)
 source=list(range(3)); dest=['ka','zu','mi']
 evidence=[0]*6
 for _ in range(32):
  x=sample(source); y=predict(target,x)^int(r.random()<noise)
  for j,h in enumerate(laws):evidence[j]+=predict(h,x)==y
 prior=max(range(6),key=evidence.__getitem__)
 new=r.choice([h for h in laws if h!=target]) if changed else target
 scores=[0]*6
 if mode==1:scores[prior]=4
 if mode==2:scores[prior]=2
 test=[sample(dest) for _ in range(128)]
 curve=[]
 for t in range(17):
  j=max(range(6),key=scores.__getitem__)
  curve.append(sum(predict(laws[j],x)==predict(new,x) for x in test)/128)
  x=sample(dest);y=predict(new,x)^int(r.random()<noise)
  for j,h in enumerate(laws):scores[j]+=predict(h,x)==y
  if mode==2 and t==3:scores[prior]-=2
 return curve
for noise in (0,.1,.25):
 for changed in (False,True):
  for mode in range(3):
   a=[run(280000+s,noise,mode,changed) for s in range(1000)]
   print(json.dumps(dict(noise=noise,changed=changed,mode=mode,accuracy=[sum(x[i] for x in a)/len(a) for i in (0,2,4,8,16)])))
