import csv, statistics as st, sys
from collections import defaultdict
print('experiment,shift,noise,n,mode,accuracy_pct,delta_pp,lo95,hi95,worst_seed_pp,median_target_ns,median_source_ns')
for path,ref,count in [('raw.csv',1,4),('library.csv',0,3)]:
    g=defaultdict(list)
    for r in csv.DictReader(open(path)):
        g[tuple(int(r[k]) for k in ('shift','noise','n','mode','seed','task'))].append(r)
    assert len(g)==8*count*64*6
    for key,rs in g.items():
        assert sorted(int(r['rep']) for r in rs)==[0,1,2]
        assert len({(r['hits'],r['chosen'],r['code']) for r in rs})==1
    for shift in [0,1]:
        for noise in [10,30]:
            for n in [32,128]:
                for m in range(count):
                    means,ds,times,pre=[],[],[],[]
                    for seed in range(64):
                        a,b=[],[]
                        for k in range(6):
                            def get(i):return g[shift,noise,n,i,seed,k]
                            rs=get(m)
                            a.append(int(rs[0]['hits'])/15.36)
                            b.append(int(get(ref)[0]['hits'])/15.36)
                            times.append(st.median(int(r['target_ns']) for r in rs))
                            pre.append(int(rs[0]['source_ns']) if m!=ref else 0)
                        means.append(st.mean(a))
                        ds.append(st.mean(a)-st.mean(b))
                    mu=st.mean(ds)
                    e=1.998*st.stdev(ds)/8
                    print(path,shift,noise,n,m,*(round(x,4) for x in (st.mean(means),mu,mu-e,mu+e,min(ds),st.median(times),st.median(pre))),sep=',')
