"""Single-pass byte prediction with exact and digit-normalized contexts."""
import csv, time, json, math, random, statistics
from collections import Counter,defaultdict
from pathlib import Path
import create,blind
DIGITS=bytes.maketrans(b'0123456789',b'##########')
old=(3,5,8,13,21,34,55)
short=(1,2,3,5,8,13)
def stream(dataset):
    groups=defaultdict(dict)
    root=Path('../lab41/round.j4CopB')
    path=root/'lab41/transfer.csv' if dataset=='transfer' else Path(dataset+'.csv')
    with path.open() as f:
        for r in csv.DictReader(f):
            groups[r['file']][int(r['i'])]=(int(r['p64']),int(r['y']))
    for name,rows in groups.items():
        if dataset=='transfer':
            assert Path(name).name==name
            data=(root/name).read_bytes()
        else:
            k,seed=name[6:].split('_')
            data=(create if dataset=='fresh' else blind).make(int(k),int(seed))
        assert all(data[i]==y for i,(p,y) in rows.items())
        yield data,rows

def run(buf,rows,mode):
    raw=defaultdict(Counter)
    folded=defaultdict(Counter)
    weights=defaultdict(lambda:[0]*4)
    right=0; base_calls=0
    hist=b''
    def find(table,h,lengths,strict=False):
        for k in reversed(lengths):
            if k>len(h):continue
            c=table.get(h[-k:])
            if c:
                x,n=c.most_common(1)[0]
                if not strict or k>=8 or (n>=2 and n/sum(c.values())>=.7):return x
        return None
    sizes=old if mode=='online42' else short
    for i in range(len(buf)):
        norm=hist.translate(DIGITS)
        if i in rows:
            base=rows[i][0]
            p=find(raw,hist,sizes,mode=='online42')
            if mode=='gate':
                q=find(folded,norm,short)
                key=(any(48<=v<=57 for v in hist[-8:]),p==q)
                score=weights[key]
                choices=[p,q,base,find(raw,hist,(1,))]
                action=max((j for j,v in enumerate(choices) if v is not None),key=score.__getitem__)
                ans=choices[action]
                base_calls+=1
            elif mode=='p64' or p is None:
                ans=base; base_calls+=1
            elif mode=='fold':
                q=find(folded,norm,short)
                ans=p if q is None else q
            else:ans=p
        # Reveal one byte only after the decision.
        y=buf[i]
        if i in rows:
            right+=ans==y
            if mode=='gate':
                for j,v in enumerate(choices):score[j]=.97*score[j]+int(v==y)
        if mode!='p64':
            for k in sizes:
                if k>i:break
                raw[hist[-k:]][y]+=1
                if mode in ('fold','gate'):folded[norm[-k:]][y]+=1
        hist=hist[-54:]+bytes([y])
    return right,base_calls

if __name__=='__main__':
 rng=random.Random(18495)
 out={}
 for ds in ['transfer','fresh','blind']:
    samples=list(stream(ds))
    modes=['p64','online42','short','fold','gate']
    out[ds]={'n':[len(r) for b,r in samples]}
    for rep in range(3):
        rng.shuffle(modes)
        for name in modes:
            start=time.process_time_ns()
            hits,calls=zip(*(run(b,r,name) for b,r in samples))
            dt=round((time.process_time_ns()-start)/1e6,3)
            row=out[ds].setdefault(name,dict(hits=hits,total=sum(hits),calls=sum(calls),ms=[]))
            assert row['hits']==hits
            row['ms'].append(dt)
 print(json.dumps(out))
