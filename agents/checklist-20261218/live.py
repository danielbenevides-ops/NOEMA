"""Actual calls to the native Scale40 model. No prediction cache."""
import json,random,time,ctypes as c
from collections import defaultdict,Counter
from pathlib import Path
import plastic as p
from blend import predict,final
start=time.perf_counter()
m=c.CDLL('../lab42/scale40.so')
assert m.init(b'../scale40/data',b'../scale40/best')==0
init=time.perf_counter()-start
def score(buf,rows,mode):
 raw=defaultdict(Counter)
 norm=defaultdict(Counter)
 win=0
 hits=calls=used=n=0
 for i in range(len(buf)):
    h=buf[max(0,i-64):i]
    if mode!='online42':
        z=h[-13:].translate(p.DIGITS)
    if i in rows:
        n+=1
        a=predict(raw,h,p.old,True) if mode!='fold' else None
        b=predict(norm,z,p.short) if mode!='online42' else None
        take=mode=='fold' or (mode=='budget' and win>3)
        used+=take
        audit=mode=='budget' and (not take or n%16==0)
        if (b if take else a) is None or (audit and (a is None or b is None)):
            margin=c.c_float()
            base=m.predict(h[::-1],c.byref(margin))
            assert base==rows[i][0]
            calls+=1
            if a is None:a=base
            if b is None:b=base
        yhat=b if take else a
    y=buf[i]
    if i in rows:
        hits+=yhat==y
        if audit or (mode=='budget' and a is not None and b is not None):
            win=max(-40,min(40,win+(b==y)-(a==y)))
    if mode!='fold':
        for k in p.old:
            if k>i:break
            raw[h[-k:]][y]+=1
    if mode!='online42':
        for k in p.short:
            if k>i:break
            norm[z[-k:]][y]+=1
 return hits,calls,used
rng=random.Random(18843)
print(json.dumps(dict(init=init)),flush=True)
for ds in ['blind','finalset','fresh','transfer']:
 samples=list(final() if ds=='finalset' else p.stream(ds))
 for rep in range(3):
    modes=['online42','fold','budget']
    rng.shuffle(modes)
    for mode in modes:
        t=time.perf_counter()
        points=[score(b,r,mode) for b,r in samples]
        dt=time.perf_counter()-t
        print(json.dumps(dict(ds=ds,rep=rep,mode=mode,seconds=dt,points=points)),flush=True)
