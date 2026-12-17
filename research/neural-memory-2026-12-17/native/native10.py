import random,json
# Induce reusable concepts as frequent adjacent symbol pairs, without a supplied dictionary.
def run(seed,shift,mode):
 r=random.Random(seed)
 words=r.sample([(a,b) for a in range(16) for b in range(16) if a!=b],8)
 counts={}; singles={}; train=[]
 for _ in range(128):
  seq=[v for j in range(4) for v in r.choice(words)]
  train.append(seq)
  for a,b in zip(seq,seq[1:]):counts[a,b]=counts.get((a,b),0)+1
  for a in seq:singles[a]=singles.get(a,0)+1
 if mode==0: dictionary=set()
 elif mode==1:dictionary=set(sorted(counts,key=counts.get,reverse=True)[:8])
 else:dictionary=set(sorted(counts,key=lambda p:counts[p]/(singles[p[0]]*singles[p[1]])**.5,reverse=True)[:8])
 # test sequences with hidden boundaries; random offset avoids assuming pair alignment
 hit=pred=actual=tokens=0
 for _ in range(128):
  seq=[]; boundaries=set()
  for j in range(4):
   if r.random()<shift:seq.append(r.randrange(16))
   boundaries.add(len(seq));seq.extend(r.choice(words))
  i=0;actual+=len(boundaries)
  while i<len(seq):
   tokens+=1
   if i+1<len(seq) and tuple(seq[i:i+2]) in dictionary:
    pred+=1;hit+=i in boundaries;i+=2
   else:i+=1
 return hit,pred,actual,tokens,len(dictionary&set(words)),sum(len(x) for x in train)
for shift in (0,.1,.3):
 for mode in range(3):
  rows=[run(s+210000,shift,mode) for s in range(500)]
  h,p,a,t,d,tr=map(sum,zip(*rows))
  print(json.dumps(dict(shift=shift,mode=mode,precision=h/max(1,p),recall=h/a,tokens=t,concept_recovery=d/4000,training_symbols=tr)))
