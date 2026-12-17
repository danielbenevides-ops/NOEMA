import random,json,itertools
def run(seed,noise,mode):
 r=random.Random(seed); n=5
 words=[r.sample(range(100),n),r.sample(range(100,200),n)]
 order=r.randrange(2)
 pairs=list(itertools.product(range(n),repeat=2));r.shuffle(pairs)
 train,test=pairs[:15],pairs[15:]
 def phrase(a,b):
  p=(words[0][a],words[1][b]);return p[::-1] if order else p
 # Learn position-to-role mappings and token meanings from paired observations.
 counts={}; exact={}; role=[[0,0],[0,0]]
 for _ in range(4):
  for a,b in train:
   p=phrase(a,b); y=(a,b)
   if r.random()<noise:y=(r.randrange(n),r.randrange(n))
   exact[p]=y
   for pos,w in enumerate(p):
    for k in range(2):
     counts.setdefault((pos,w,k),[0]*n)[y[k]]+=1
 # Choose grammar by consistency of word meanings across observations.
 scores=[]
 for o in range(2):
  scores.append(sum(max(v) for (pos,w,k),v in counts.items() if k==(pos^o)))
 o=max(range(2),key=scores.__getitem__)
 correct=0
 for a,b in test:
  p=phrase(a,b)
  if mode:
   pred=[0,0]
   for pos,w in enumerate(p):
    k=pos^o;v=counts.get((pos,w,k),[0]*n);pred[k]=max(range(n),key=v.__getitem__)
   pred=tuple(pred)
  else:pred=exact.get(p,(0,0))
  correct+=pred==(a,b)
 return correct/len(test),o==order
for noise in (0,.1,.25,.4):
 for mode in (0,1):
  a=[run(340000+s,noise,mode) for s in range(2000)]
  print(json.dumps(dict(noise=noise,mode=mode,accuracy=sum(x[0] for x in a)/len(a),grammar=sum(x[1] for x in a)/len(a))))
