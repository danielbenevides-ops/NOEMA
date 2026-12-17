import random, json, time
def run(seed,mode):
 rng=random.Random(seed); p=random.Random(seed+10000)
 walls=set(rng.sample(range(1,24),4)); starts=[rng.choice([s for s in range(24) if s not in walls]) for _ in range(60)]
 q=[[0.0]*4 for _ in range(25)]; wins=[]; actions=[]
 for ep,s in enumerate(starts):
  win=0
  for t in range(32):
   if mode=='random' or p.random()<max(.05,.5*(1-ep/60)):a=p.randrange(4)
   else:
    best=max(q[s]);a=p.choice([i for i,v in enumerate(q[s]) if v==best])
   x,y=s%5,s//5;dx,dy=((1,0),(-1,0),(0,1),(0,-1))[a];x+=dx;y+=dy
   n=y*5+x if 0<=x<5 and 0<=y<5 else s
   if n in walls:n=s
   r=1 if n==24 else -.01
   q[s][a]+=.3*(r+(0 if n==24 else .95*max(q[n]))-q[s][a])
   s=n
   if s==24:win=1;break
  wins.append(win);actions.append(t+1)
 return wins,actions
if __name__=='__main__':
 for mode in ('random','qlearning'):
  t=time.perf_counter();w=[0]*60;a=[0]*60
  for seed in range(300):
   x,y=run(seed,mode);w=[i+j for i,j in zip(w,x)];a=[i+j for i,j in zip(a,y)]
  print(json.dumps(dict(mode=mode,episodes=18000,success=sum(w)/18000,last10=sum(w[-10:])/3000,actions=sum(a)/18000,last10_actions=sum(a[-10:])/3000,seconds=time.perf_counter()-t)))
