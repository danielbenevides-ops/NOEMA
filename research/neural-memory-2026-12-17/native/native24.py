import random,json,collections
class Core:
 def __init__(self,shared):
  self.shared=shared;self.memory={};self.count=collections.Counter()
 def observe(self,context,x,y):
  k=(context,x);self.memory.setdefault(k,collections.Counter())[y]+=1
 def infer(self,context,x):
  c=self.memory.get((context,x),{})
  if not c:return None,0
  y=max(c,key=c.get);return y,c[y]/sum(c.values())
 def act(self,context,s,g,actions):
  q=collections.deque([(s,None)]);seen={s}
  while q:
   x,a=q.popleft()
   if x==g:return a
   for b in actions:
    y,p=self.infer(context,(x,b))
    if p>=.8 and y not in seen:seen.add(y);q.append((y,b if a is None else a))
  return min(actions,key=lambda a:self.count[context,s,a])
def run(seed,shared):
 r=random.Random(seed);n=12;actions=list(range(3));world=[r.sample(range(n),n) for _ in actions]
 c=Core(shared);words=r.sample(range(100,200),n)
 # Ground goal symbols using demonstrations.
 for i,w in enumerate(words):c.observe('lex',w,i)
 for s in range(n):
  for a in actions:
   if r.random()<.6:c.observe('world',(s,a),world[a][s])
 if not shared:c.memory={k:v for k,v in c.memory.items() if k[0]=='lex'}
 results=[];steps=0
 for ep in range(30):
  s,g=r.sample(range(n),2);goal,p=c.infer('lex',words[g]);t=0
  while s!=goal and t<24:
   a=c.act('world',s,goal,actions);y=world[a][s]
   c.observe('world',(s,a),y);c.count['world',s,a]+=1;s=y;t+=1
  results.append((s==g,t))
 return results
for mode in (0,1):
 a=[run(420000+s,mode) for s in range(1000)]
 print(json.dumps(dict(mode=mode,success=[sum(z[0] for x in a for z in x[k:k+5])/5000 for k in (0,5,25)],steps=[sum(z[1] for x in a for z in x[k:k+5])/5000 for k in (0,5,25)])))
