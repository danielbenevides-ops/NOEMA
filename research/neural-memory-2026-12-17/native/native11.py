import random,collections,json,time
def merge(seq,p,k):
 out=[];i=0
 while i<len(seq):
  if i+1<len(seq) and (seq[i],seq[i+1])==p:out.append(k);i+=2
  else:out.append(seq[i]);i+=1
 return out
def run(seed,shift,mode):
 r=random.Random(seed)
 words=r.sample([(a,b) for a in range(16) for b in range(16) if a!=b],8)
 phrases=r.sample([(a,b) for a in range(8) for b in range(8) if a!=b],6)
 def sample(n,noise):
  out=[]
  for _ in range(n):
   a,b=r.choice(phrases);out.extend(words[a]+words[b])
   if r.random()<noise:out.append(r.randrange(16))
  return out
 train=[sample(8,0) for _ in range(64)]
 test=[sample(8,shift) for _ in range(64)]
 original=sum(map(len,test)); rules=[]
 for k in range(16,80):
  counts=collections.Counter(p for s in train for p in zip(s,s[1:]) if mode==2 or max(p)<16)
  if not counts or mode==0:break
  p,_=counts.most_common(1)[0]
  nxt=[merge(s,p,k) for s in train]
  gain=sum(map(len,train))-sum(map(len,nxt))
  if gain<=4:break
  train=nxt;rules.append(p)
 encoded=test
 for k,p in enumerate(rules,16):encoded=[merge(s,p,k) for s in encoded]
 def expand(k):
  if k<16:return [k]
  a,b=rules[k-16];return expand(a)+expand(b)
 assert all([v for k in s for v in expand(k)]==t for s,t in zip(encoded,test))
 depth=max([len(expand(k)) for k in range(16,16+len(rules))],default=1)
 return original,sum(map(len,encoded))+2*len(rules),len(rules),depth
for shift in (0,.1,.3):
 for mode in range(3):
  t=time.perf_counter();a=[run(s+220000,shift,mode) for s in range(200)]
  o,c,n,d=map(sum,zip(*a))
  print(json.dumps(dict(shift=shift,mode=mode,ratio=c/o,rules=n/200,max_span_mean=d/200,seconds=time.perf_counter()-t)),flush=True)
