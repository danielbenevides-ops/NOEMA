import random,itertools,json,collections
def task(seed,noise):
 r=random.Random(seed); masks=list(range(1,64)); target=r.choice(masks); sign=r.randrange(2); ev=[0]*63
 rows=[]
 for t in range(1,33):
  x=r.randrange(64); y=((x&target).bit_count()%2)^sign^int(r.random()<noise)
  for i,m in enumerate(masks):ev[i]+=1 if (x&m).bit_count()%2==y else -1
  rank=sorted(range(63),key=lambda i:-abs(ev[i]))
  i,j=rank[:2]; margin=abs(ev[i])-abs(ev[j])
  key=(min(t//4,8),min(margin//2,8),min(int(abs(ev[i])/t*4),4))
  rows.append((key,margin,int(masks[i]==target and int(ev[i]<0)==sign)))
 return rows
# Learn empirical confidence from past tasks, not test labels.
stats=collections.defaultdict(lambda:[0,0])
for s in range(3000):
 for key,margin,ok in task(250000+s,(0,.1,.25)[s%3]):
  stats[key][0]+=ok;stats[key][1]+=1
def confidence(key):
 a,b=stats.get(key,(0,0));return (a+1)/(b+2)
for noise in (0,.1,.25,.35):
 rows=[task(260000+s,noise) for s in range(1000)]
 for mode in ('fixed','learned','full'):
  correct=steps=accepted=errors=0
  for row in rows:
   for t,(key,margin,ok) in enumerate(row,1):
    stop=(margin>=6 if mode=='fixed' else confidence(key)>=.95 if mode=='learned' else False)
    if stop or t==32:
     correct+=ok;steps+=t;accepted+=stop;errors+=stop and not ok;break
  print(json.dumps(dict(noise=noise,mode=mode,accuracy=correct/1000,mean_examples=steps/1000,coverage=accepted/1000,accepted_error=errors/max(1,accepted))))
