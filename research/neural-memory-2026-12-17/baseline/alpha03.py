import random, collections, time
def trial(seed,mode):
 rng=random.Random(seed); policy=random.Random(seed+10000)
 maps=[set(rng.sample(range(1,24),4)) for _ in range(2)]
 starts=[[rng.choice([i for i in range(24) if i not in maps[(ep//10)%2]]) for _ in range(1)][0] for ep in range(60)]
 banks=[{},{}]; active=0; wins=[]; errors=0; switches=0; evidence=0
 def act(s,m):
  q=collections.deque([(s,None)]);seen={s};frontier=None
  while q:
   u,first=q.popleft()
   for a in range(4):
    f=a if first is None else first
    if (u,a) not in m:
     if frontier is None:frontier=f
     continue
    v=m[u,a]
    if v==24:return f
    if v not in seen:seen.add(v);q.append((v,f))
  return frontier if frontier is not None else policy.randrange(4)
 for ep,s in enumerate(starts):
  walls=maps[(ep//10)%2];win=0
  for t in range(32):
   m=banks[active];a=act(s,m);x,y=s%5,s//5;dx,dy=((1,0),(-1,0),(0,1),(0,-1))[a];x+=dx;y+=dy
   n=y*5+x if 0<=x<5 and 0<=y<5 else s
   if n in walls:n=s
   k=(s,a);bad=k in m and m[k]!=n;errors+=bad
   if mode==1 and bad:
    other=banks[1-active]
    if other.get(k)==n or (k not in other and evidence>=1):
     active=1-active;switches+=1;evidence=0
    else:evidence+=1
   elif not bad:evidence=max(0,evidence-1)
   banks[active][k]=n;s=n
   if s==24:win=1;break
  wins.append(win)
 return wins,errors,sum(map(len,banks)),switches
for mode in (0,1):
 sums=[0]*60;e=m=sw=0;t=time.perf_counter()
 for seed in range(300):
  w,a,b,c=trial(seed,mode);sums=[x+y for x,y in zip(sums,w)];e+=a;m+=b;sw+=c
 print(mode,'success',sum(sums)/18000,'blocks',[round(sum(sums[i:i+10])/3000,4) for i in range(0,60,10)],'errors',e,'entries',m/300,'switches',sw,'seconds',time.perf_counter()-t)
