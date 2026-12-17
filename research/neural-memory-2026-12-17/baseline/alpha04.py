import random, collections, json, tempfile, pathlib, os, time
class Memory:
 def __init__(self,cap):self.cap=cap;self.data=collections.OrderedDict()
 def put(self,k,v):
  self.data[k]=v;self.data.move_to_end(k)
  if len(self.data)>self.cap:self.data.popitem(last=False)
 def save(self,p):
  tmp=p.with_suffix('.tmp');tmp.write_text(json.dumps([self.cap,list(self.data.items())]));os.replace(tmp,p)
 @classmethod
 def load(cls,p):
  cap,rows=json.loads(p.read_text());m=cls(cap)
  for k,v in rows:m.put(tuple(k),v)
  return m
def trial(seed,cap,retain,p):
 rng=random.Random(seed);walls=set(rng.sample(range(1,24),4));m=Memory(cap);wins=[];steps=[]
 for ep in range(30):
  if ep==15:
   m.save(p);old=list(m.data.items());m=Memory.load(p);assert list(m.data.items())==old
   if not retain:m=Memory(cap)
  s=rng.choice([i for i in range(24) if i not in walls]);win=0
  for t in range(32):
   q=collections.deque([(s,None)]);seen={s};front=None;a=None
   while q and a is None:
    u,first=q.popleft()
    for b in range(4):
     f=b if first is None else first
     if (u,b) not in m.data:
      if front is None:front=f
      continue
     v=m.data[u,b]
     if v==24:a=f;break
     if v not in seen:seen.add(v);q.append((v,f))
   if a is None:a=front if front is not None else 0
   x,y=s%5,s//5;dx,dy=((1,0),(-1,0),(0,1),(0,-1))[a];x+=dx;y+=dy
   n=y*5+x if 0<=x<5 and 0<=y<5 else s
   if n in walls:n=s
   m.put((s,a),n);assert len(m.data)<=cap;s=n
   if s==24:win=1;break
  wins.append(win);steps.append(t+1)
 return wins,steps
with tempfile.TemporaryDirectory() as d:
 p=pathlib.Path(d)/'memory.json'
 for cap in (16,32,64,96):
  for retain in (False,True):
   w=[0]*30;st=[0]*30
   for seed in range(300):
    a,b=trial(seed,cap,retain,p);w=[x+y for x,y in zip(w,a)];st=[x+y for x,y in zip(st,b)]
   print(cap,retain,'before',sum(w[:15])/4500,'restart_first',w[15]/300,'after5',sum(w[15:20])/1500,'steps_after5',sum(st[15:20])/1500)
