import random, itertools, json, math
# Compositional circuits: unary and pairwise parity, signed local evidence.
def run(seed,noise,adaptive):
 r=random.Random(seed); features=[1<<i for i in range(12)]
 pairs=[a|b for a,b in itertools.combinations(features,2)]
 target=r.choice(pairs); polarity=r.randrange(2)
 masks=features+pairs; evidence=[0]*len(masks)
 pool=[r.getrandbits(12) for _ in range(512)]
 test=[r.getrandbits(12) for _ in range(128)]
 def bit(x,m):return (x&m).bit_count()&1
 curve=[]; errors=accepted=ops=0
 for t in range(48):
  ranked=sorted(range(len(masks)),key=lambda i:abs(evidence[i]),reverse=True)
  if adaptive==1 or (adaptive==2 and t>=2 and t<24 and abs(evidence[ranked[0]])-abs(evidence[ranked[1]])<4):
   top=ranked[:8]
   def score(x):
    v=sum(bit(x,masks[i])^int(evidence[i]<0) for i in top)
    return min(v,len(top)-v)
   x=max(pool[:16],key=score);pool.remove(x);ops+=16*len(top)
  else:x=pool.pop(0)
  y=bit(x,target)^polarity^int(r.random()<noise)
  for i,m in enumerate(masks):evidence[i]+=1 if bit(x,m)==y else -1
  ops+=len(masks)
  ranked=sorted(range(len(masks)),key=lambda i:abs(evidence[i]),reverse=True)
  i,j=ranked[:2]; margin=abs(evidence[i])-abs(evidence[j])
  correct=sum((bit(z,masks[i])^int(evidence[i]<0))==(bit(z,target)^polarity) for z in test)
  curve.append(correct/len(test))
  if margin>=6:accepted+=len(test);errors+=len(test)-correct
 return curve,accepted,errors,ops
for noise in (0,.1,.25):
 for active in (0,1,2):
  sums=[0]*48;a=e=o=0
  for seed in range(300):
   c,b,d,f=run(seed+140000,noise,active);sums=[x+y for x,y in zip(sums,c)];a+=b;e+=d;o+=f
  print(json.dumps(dict(noise=noise,active=active,accuracy=[round(sums[i]/300,5) for i in (3,7,15,31,47)],coverage=a/(300*48*128),selective_error=e/max(1,a),counted_ops=o)))
