import random,json,math
def run(seed,noise,mode):
 r=random.Random(seed); target=r.randrange(1,64); sign=r.randrange(2)
 # Independent validation examples never used to choose the hypothesis being validated.
 ev=[0]*63; validation=[]; accepted=False; ok=False
 for t in range(1,129):
  x=r.randrange(64); y=((x&target).bit_count()%2)^sign^int(r.random()<noise)
  if t%4!=0:
   for i in range(63):ev[i]+=1 if ((x&(i+1)).bit_count()%2)==y else -1
  else:validation.append((x,y))
  if t not in (32,64,96,128):continue
  i=max(range(63),key=lambda i:abs(ev[i])); m=i+1; s=int(ev[i]<0);ok=m==target and s==sign
  k=sum(((x&m).bit_count()%2)^s==y for x,y in validation); n=len(validation)
  # exact one-sided binomial tail under chance agreement; four looks, union bound.
  p=sum(math.comb(n,j) for j in range(k,n+1))/2**n
  if mode==0:accepted=abs(ev[i])-sorted(map(abs,ev))[-2]>=6
  else:accepted=p<=.05/4
  if accepted:break
 return accepted,ok,t
for noise in (0,.1,.25,.35,.5):
 for mode in (0,1):
  a=[run(270000+s,noise,mode) for s in range(1000)]
  n=sum(x[0] for x in a); err=sum(x[0] and not x[1] for x in a)
  print(json.dumps(dict(noise=noise,mode=mode,coverage=n/1000,accepted_error=err/max(1,n),wrong_accepts=err,mean_examples=sum(x[2] for x in a)/1000)),flush=True)
