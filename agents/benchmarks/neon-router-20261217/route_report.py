import csv,statistics as st,sys
from collections import defaultdict
groups=defaultdict(list)
for r in csv.DictReader(open(sys.argv[1])):
    groups[int(r['scenario']),int(r['mode']),int(r['seed'])].append(r)
assert len(groups)==6*7*128
print('scenario,mode,accuracy_pct,median_ns_output,delta_pp_vs_dense,low95,high95,worst_pp,dense_pct,inhibit_pct,short_pct,long_pct')
for sc in range(6):
    for m in range(7):
        acc,times,deltas=[],[],[]
        uses=[]
        for seed in range(10500,10628):
            rs=groups[sc,m,seed]
            assert sorted(int(r['rep']) for r in rs)==[0,1,2]
            counts={tuple(int(r[k]) for k in ('hits','dense','inhibit','short','long')) for r in rs}
            assert len(counts)==1
            h,*u=counts.pop()
            assert sum(u)==(3900 if m>=4 else 0)
            uses.append(u)
            acc.append(h/234)
            deltas.append((h-int(groups[sc,0,seed][0]['hits']))/234)
            times.append(st.median(int(r['ns']) for r in rs)/24000)
        mu=st.mean(deltas)
        err=1.96*st.stdev(deltas)/128**.5
        vals=[st.mean(acc),st.median(times),mu,mu-err,mu+err,min(deltas)]
        print(sc,m,*(round(x,5) for x in vals),*(round(st.mean(col)/39,4) if m>=4 else '' for col in zip(*uses)),sep=',')
