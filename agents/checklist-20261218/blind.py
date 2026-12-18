import csv,random,time
from create import init,predict
def make(k,s):
 r=random.Random(s)
 out=''
 for i in range(300):
  a,b=r.randrange(1000),r.randrange(100)
  out+=(f'if count[{a}] >= {b}:\n    total += {b}\n',
        f'<record id="{a}" status="{b}"/>\n',
        f'2026-12-{1+i%28:02}T{a%24:02}:{b%60:02}:00 level={r.choice(["warn","ok","error"])}\n',
        f'SELECT field_{b} FROM jobs WHERE id={a};\n',
        ''.join(r.choice("ACGT") for _ in range(30))+'\n')[k]
 return out[:2112].encode()
if __name__=='__main__':
 init()
 t=time.monotonic()
 with open("blind.csv","w") as out:
  w=csv.writer(out);w.writerow("file i y p32 p64 m32 m64".split())
  for seed in (51281,81431):
   for k in range(5):
    buf=make(k,seed)
    for i in range(64,len(buf),4):
     w.writerow([f'domain{k}_{seed}',i,buf[i],*predict(buf[i-64:i][::-1])])
 print(time.monotonic()-t)
