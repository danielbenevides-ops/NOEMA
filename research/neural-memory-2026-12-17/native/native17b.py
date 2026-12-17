import random,json,itertools
# Discover reusable programs by composing primitives; evaluator is external.
def run(seed,transfer):
 r=random.Random(seed)
 n=17
 ops=[tuple((x+1)%n for x in range(n)),tuple((x*2)%n for x in range(n)),tuple((-x)%n for x in range(n))]
 def compose(a,b):return tuple(b[x] for x in a)
 lib=list(ops); costs=[]; solved=[]; novel=[]
 for task in range(24):
  p=tuple(range(n))
  for _ in range(2 if task<12 else 4):p=compose(p,r.choice(ops))
  train=r.sample(range(n),8); test=[x for x in range(n) if x not in train]
  pool=list(lib if transfer==1 else ops);
  if transfer==2:pool=sorted(lib,key=lambda q:-sum(q[x]==p[x] for x in train[:2]))[:6];pool=list(dict.fromkeys(pool+ops))
  seen=set(pool); count=0; found=None
  for depth in range(4):
   for q in pool:
    count+=1
    if all(q[x]==p[x] for x in train):found=q;break
   if found is not None:break
   nxt=[]
   for a in pool:
    for b in (lib if transfer==1 else ops):
     q=compose(a,b)
     if q not in seen:seen.add(q);nxt.append(q)
   pool=nxt
  ok=found is not None and all(found[x]==p[x] for x in test)
  # only training evidence is used to consolidate; test is evaluator-only
  if transfer and found is not None and found not in lib:lib.append(found)
  costs.append(count);solved.append(ok);novel.append(len(lib)-3)
 return sum(solved[12:])/12,sum(costs[12:])/12,novel[-1]
for mode in (0,1,2):
 a=[run(300000+s,mode) for s in range(500)]
 print(json.dumps(dict(mode=mode,heldout_accuracy=sum(x[0] for x in a)/len(a),candidate_evaluations=sum(x[1] for x in a)/len(a),learned_macros=sum(x[2] for x in a)/len(a))))
