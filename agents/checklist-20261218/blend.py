import collections,csv,json,random,time
from pathlib import Path
import plastic as p
from finalset import sources
from collections import Counter,defaultdict

def final():
    tables=defaultdict(dict)
    for r in csv.DictReader(open('finalset.csv')):
        tables[r['file']][int(r['i'])]=(int(r['p64']),int(r['y']))
    for name,b in sources():
        rows=tables[name]
        assert rows and all(b[i]==y for i,(_,y) in rows.items())
        yield b,rows

def predict(bank,h,lengths,strict=False):
    for k in reversed(lengths):
        if k>len(h):continue
        c=bank.get(h[-k:])
        if c:
            x,n=c.most_common(1)[0]
            if not strict or k>=8 or (n>=2 and n/sum(c.values())>=.7):return x
    return None

def blend(buf,rows):
    raw=defaultdict(Counter)
    norm=defaultdict(Counter)
    win=0
    correct=calls=uses=0
    for i in range(len(buf)):
        h=buf[max(0,i-55):i]
        z=h[-13:].translate(p.DIGITS)
        if i in rows:
            a=predict(raw,h,p.old,True)
            b=predict(norm,z,p.short)
            if a is None or b is None:
                base=rows[i][0]
                calls+=1
                if a is None:a=base
                if b is None:b=base
            ans=b if win>3 else a
            uses+=win>3
        y=buf[i]
        if i in rows:
            correct+=ans==y
            win=max(-40,min(40,win+(b==y)-(a==y)))
        for bank,s,lengths in ((raw,h,p.old),(norm,z,p.short)):
            for k in lengths:
                if k>i:break
                bank[s[-k:]][y]+=1
    return correct,calls,uses

def main():
    rng=random.Random(48010)
    result={}
    for name in ['transfer','fresh','blind','finalset']:
        samples=list(final() if name=='finalset' else p.stream(name))
        result[name]={'n':[len(rows) for _,rows in samples]}
        order=['online42','fold','blend','p64']
        for rep in range(3):
            rng.shuffle(order)
            for m in order:
                start=time.process_time()
                scores=[blend(b,r) if m=='blend' else (*p.run(b,r,m),0) for b,r in samples]
                ms=round((time.process_time()-start)*1000,2)
                hits,calls,uses=zip(*scores)
                v=result[name].setdefault(m,dict(total=sum(hits),hits=hits,calls=sum(calls),fold_count=sum(uses),ms=[]))
                assert v['hits']==hits
                v['ms'].append(ms)
    print(json.dumps(result))
if __name__=='__main__':main()
