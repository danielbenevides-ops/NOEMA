import random,json,itertools
# Ground arbitrary words in observed state transitions, then interpret unseen word combinations.
def run(seed,noise,mode):
 r=random.Random(seed)
 # world: three binary properties; actions toggle one property.
 names=r.sample(range(100,200),3); actions=r.sample(range(200,300),3)
 objmap={w:[0]*3 for w in names}; actmap={w:[0]*3 for w in actions}
 for _ in range(36):
  i=r.randrange(3); j=r.randrange(3); before=r.randrange(8)
  after=before^(1<<j)
  observed_i=r.randrange(3) if r.random()<noise else i
  observed_after=r.randrange(8) if r.random()<noise else after
  objmap[names[i]][observed_i]+=1
  for k in range(3):actmap[actions[j]][k]+=int((before^observed_after)==1<<k)
 # commands refer to a property and an action; output observed property after action.
 # hold out three word pairs from supervised command demonstrations.
 held={(i,(i+1)%3) for i in range(3)}
 table={}
 for i,j in itertools.product(range(3),repeat=2):
  if (i,j) not in held:
   table[names[i],actions[j]]=(i,j)
 correct=total=0
 for i,j in sorted(held):
  for x in range(8):
   if mode==0:
    pred=(x>>i)&1 if False else 0
   else:
    a=max(range(3),key=objmap[names[i]].__getitem__)
    b=max(range(3),key=actmap[actions[j]].__getitem__)
    pred=((x^(1<<b))>>a)&1
   correct+=pred==(((x^(1<<j))>>i)&1);total+=1
 return correct/total, sum(max(range(3),key=objmap[w].__getitem__)==i for i,w in enumerate(names))/3,sum(max(range(3),key=actmap[w].__getitem__)==i for i,w in enumerate(actions))/3
for noise in (0,.1,.25,.4):
 for mode in (0,1):
  a=[run(290000+s,noise,mode) for s in range(2000)]
  print(json.dumps(dict(noise=noise,mode=mode,accuracy=sum(x[0] for x in a)/len(a),noun_grounding=sum(x[1] for x in a)/len(a),verb_grounding=sum(x[2] for x in a)/len(a))))
