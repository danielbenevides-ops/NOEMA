import csv,sys,statistics as st
from collections import defaultdict
rows=defaultdict(list)
pack={}
for r in csv.DictReader(open(sys.argv[1])):
    key=tuple(int(r[k]) for k in ('period','noise','seed'))
    if r['mode']=='pack':
        assert key not in pack
        pack[key]=int(r['ns'])
    else:
        rows[key,r['mode']].append((int(r['rep']),int(r['hits']),int(r['ns'])))
data={}
for k,runs in rows.items():
    assert sorted(i for i,h,t in runs)==list(range(5))
    assert len({h for i,h,t in runs})==1
    data[k]=runs[0][1]/234,st.median(t for i,h,t in runs)
modes=sorted({m for k,m in data})
assert len(modes)==16 and len(data)==96*8*16 and len(pack)==96*8
print("period,noise,mode,accuracy_pct,ns_per_output,vs_scalar_dense,vs_scalar_dense_incl_pack,vs_vdense,delta_pp_vs_vdense,lo95,hi95,worst_pp,vs_scalar_guard,vs_scalar_guard_incl_pack")
for p in (100,173,1000,-100):
    for n in (10,30):
        keys=[(p,n,s) for s in range(9300,9396)]
        for m in modes:
            a,t=zip(*(data[k,m] for k in keys))
            dif=[data[k,m][0]-data[k,'vdense'][0] for k in keys]
            def ratio(base,convert=False):
                return st.median(data[k,base][1]/(data[k,m][1]+(pack[k] if convert and m not in ('guard','dense') else 0)) for k in keys)
            mu=st.mean(dif)
            ci=1.96*st.stdev(dif)/len(dif)**.5
            vals=(st.mean(a),st.median(t)/24000,ratio('dense'),ratio('dense',True),ratio('vdense'),mu,mu-ci,mu+ci,min(dif),ratio('guard'),ratio('guard',True))
            print(p,n,m,*(round(v,5) for v in vals),sep=',')
