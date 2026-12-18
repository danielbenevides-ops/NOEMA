import csv,ctypes as c,json,random,time
from pathlib import Path
base=Path('..')
models=[]
def init():
 for s in ('scale39','scale40'):
  m=c.CDLL(str(base/'lab42'/(s+'.so')))
  if m.init(bytes(base/s/'data'),bytes(base/s/'best')):raise RuntimeError
  models.append(m)
def predict(h):
 margins=[c.c_float(),c.c_float()]
 p=[m.predict(h,c.byref(z)) for m,z in zip(models,margins)]
 return [*p,*(z.value for z in margins)]
def make(kind,seed):
 g=random.Random(seed)
 out=''
 for i in range(400):
  a,b=g.randrange(100),g.randrange(100)
  out+=('def f%d(x): return (x * %d + %d) %% 127\n'%(i,a,b),
        json.dumps(dict(time=i,x=a,alarm=b>75))+'\n',
        f'{i},{a},{b},{a+b}\n',
        f'{a} + {b} = {a+b}\n',
        ''.join(chr(g.randrange(32,127)) for _ in range(18))+'\n')[kind]
 return out[:2112].encode()
if __name__!="__main__": pass
else:
 init()
 start=time.monotonic() 
 with open('fresh.csv','w') as out:
  w=csv.writer(out);w.writerow('file i y p32 p64 m32 m64'.split())
  for seed in (8391,15673):
   for k in range(5):
    buf=make(k,seed)
    for i in range(64,len(buf),4):
     w.writerow([f'domain{k}_{seed}',i,buf[i],*predict(buf[i-64:i][::-1])])
 print('seconds',time.monotonic()-start)
