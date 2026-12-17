import random,json,math
class Core:
 def __init__(self,transfer):
  self.memory={};self.transfer=transfer;self.prior=None
 def features(self,x):
  a,b,c=x
  return (a==b,b==c,a==c)
 def start(self):
  self.evidence=[0]*6;self.n=0
 def learn(self,x,y):
  f=self.features(x);self.n+=1
  for j in range(6):self.evidence[j]+=1 if (f[j//2]^(j%2))==y else -1
 def rank(self):
  return sorted(range(6),key=lambda j:-(self.evidence[j]+(2 if self.transfer and j==self.prior else 0)))
 def predict(self,x):
  j=self.rank()[0];return self.features(x)[j//2]^(j%2)
 def consolidate(self):
  j,k=self.rank()[:2]
  if self.evidence[j]-self.evidence[k]>=6:
   self.prior=j;self.memory[j]=self.memory.get(j,0)+1
 def confident(self):
  j,k=self.rank()[:2]
  return self.evidence[j]-self.evidence[k]>=6
def run(seed,mode,noise):
 r=random.Random(seed);core=Core(mode);law=r.randrange(6);correct=[0]*4;accepted=errors=0
 for task in range(12):
  if task==6:law=(law+r.randrange(1,6))%6
  domain=r.sample(range(1000),4);core.start()
  def sample():return tuple(r.choice(domain) for _ in range(3))
  def truth(x):return core.features(x)[law//2]^(law%2)
  test=[sample() for _ in range(32)]
  for t in range(17):
   if task>0 and t in (0,2,4,16):
    idx=(0,2,4,16).index(t);correct[idx]+=sum(core.predict(x)==truth(x) for x in test)
   if t==16:break
   x=sample();core.learn(x,truth(x)^int(r.random()<noise))
  if core.confident():accepted+=1;errors+=core.rank()[0]!=law
  core.consolidate()
 return [v/(11*32) for v in correct],accepted,errors,len(core.memory)
for noise in (0,.1,.25):
 for mode in (0,1):
  a=[run(320000+s,mode,noise) for s in range(500)]
  print(json.dumps(dict(noise=noise,mode=mode,accuracy=[sum(x[0][i] for x in a)/500 for i in range(4)],coverage=sum(x[1] for x in a)/6000,accepted_error=sum(x[2] for x in a)/max(1,sum(x[1] for x in a)),memory=sum(x[3] for x in a)/500)))
