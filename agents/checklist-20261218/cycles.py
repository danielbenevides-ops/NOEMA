"""Transfer at fixed batch size. Persist only bounded frequency tables locally."""
from collections import OrderedDict,Counter
from pathlib import Path
import json,hashlib,time,os,tempfile,statistics
import create,blind
from plastic import DIGITS,short
from blend import predict
LIMIT=4096

def fit(bank,data):
 for i,y in enumerate(data):
    z=data[max(0,i-13):i].translate(DIGITS)
    for k in short:
        if k>i:break
        key=z[-k:]
        if key not in bank:
            if len(bank)>=LIMIT:bank.popitem(last=False)
            bank[key]=Counter()
        bank[key][y]+=1
        bank.move_to_end(key)
 return bank

def encode(bank):
 return json.dumps([[k.hex(),list(v.items())] for k,v in bank.items()],separators=(',',':')).encode()
def save(path,bank):
 payload=encode(bank)
 tmp=path.with_suffix('.tmp')
 with tmp.open('wb') as f:
    f.write(hashlib.sha256(payload).hexdigest().encode()+b'\n'+payload)
    f.flush();os.fsync(f.fileno())
 os.replace(tmp,path)
def recover(*paths):
 for path in paths:
    sig,_,body=path.read_bytes().partition(b'\n')
    if hashlib.sha256(body).hexdigest().encode()==sig:
        return OrderedDict((bytes.fromhex(k),Counter(dict(v))) for k,v in json.loads(body))
 raise ValueError('no valid snapshot')
def score(bank,b):
 return sum(predict(bank,b[i-13:i].translate(DIGITS),short)==b[i] for i in range(64,len(b),4))
def main():
 rows=[]
 with tempfile.TemporaryDirectory() as tmp:
    prev,now=Path(tmp)/'prev',Path(tmp)/'now'
    for seed in range(8):
     for k in range(5):
        # No target feedback. Paired test re-used for measuring the learning curve.
        target=blind.make(k,798000+10*seed+k)
        shifted=create.make(k,790000+10*seed+k)
        state=OrderedDict()
        for j in range(4):
            b=blind.make(k,780000+100*seed+10*k+j)
            assert b!=target and b!=shifted
            t=time.process_time()
            cold=fit(OrderedDict(),b)
            a=[score(cold,x) for x in [target,shifted]]
            cold_ms=(time.process_time()-t)*1000
            t=time.process_time()
            fit(state,b)
            w=[score(state,x) for x in [target,shifted]]
            ms=(time.process_time()-t)*1000
            if j==0:assert w==a
            t=time.process_time()
            save(now,state)
            restored=recover(now)
            assert encode(restored)==encode(state)
            if j>0:
                raw=now.read_bytes()
                now.write_bytes(raw[:-9])
                fallback=recover(now,prev)
                assert encode(fallback)==previous
                assert encode(fit(fallback,b))==encode(state)
                now.write_bytes(raw)
            state=restored
            previous=encode(state)
            os.replace(now,prev)
            rows.append([seed,k,j+1,*a,*w,len(state),round(cold_ms,3),round(ms,3),round((time.process_time()-t)*1000,3)])
 print(json.dumps(rows))
if __name__=='__main__':main()
