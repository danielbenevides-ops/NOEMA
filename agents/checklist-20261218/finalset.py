from create import init,predict
from pathlib import Path
import csv
def sources():
 for name in ('confidence','continual','curiosity','integration','recovery','synthesis'):
  yield name,(Path(name)/'run.py').read_bytes()
if __name__=='__main__':
 init()
 with open('finalset.csv','w') as out:
  w=csv.writer(out);w.writerow("file i y p32 p64 m32 m64".split())
  for name,b in sources():
   for i in range(64,len(b),4):
    w.writerow([name,i,b[i],*predict(b[i-64:i][::-1])])
