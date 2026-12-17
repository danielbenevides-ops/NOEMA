import random,collections,json
class Memory:
 def __init__(self):self.edges={}
 def add(self,a,b):self.edges.setdefault(a,collections.Counter())[b]+=1
 def predict(self,a):
  c=self.edges.get(a)
  if not c:return None,0
  b=max(c,key=c.get);return b,c[b]/sum(c.values())
 def route(self,s,g,actions):
  q=collections.deque([(s,None)]);seen={s}
  while q:
   x,first=q.popleft()
   if x==g:return first
   for a in actions:
    y,p=self.predict(('transition',x,a))
    if p>=.6 and y not in seen:seen.add(y);q.append((y,a if first is None else first))
 def forget(self,a):self.edges.pop(a,None)
def run(seed,mode):
 r=random.Random(seed);n=12;actions=range(3)
 world=[r.sample(range(n),n) for _ in actions];words=r.sample(range(100,200),n)
 m=Memory();vis=collections.Counter();out=[]
 for i,w in enumerate(words):m.add(('word',w),i)
 for ep in range(60):
  if ep==30:world[0]=r.sample(range(n),n)
  s,g=r.sample(range(n),2);goal,_=m.predict(('word',words[g]));t=0;errors=0
  while s!=goal and t<24:
   a=m.route(s,goal,actions)
   if a is None:a=min(actions,key=lambda a:vis[s,a])
   k=('transition',s,a);pred,p=m.predict(k);y=world[a][s]
   if pred is not None and pred!=y:
    errors+=1
    if mode:m.forget(k)
   m.add(k,y);vis[s,a]+=1;s=y;t+=1
  out.append((s==g,t,errors))
 return out
for mode in (0,1):
 a=[run(430000+s,mode) for s in range(1000)]
 print(json.dumps(dict(mode=mode,phases=[[sum(z[i] for x in a for z in x[k:k+5])/5000 for i in range(3)] for k in (0,25,30,35,55)])))
