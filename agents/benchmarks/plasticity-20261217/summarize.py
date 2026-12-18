import csv, sys, statistics as st
from collections import defaultdict

rows = defaultdict(list)
for r in csv.DictReader(open(sys.argv[1])):
    rows[int(r['period']), int(r['noise']), r['mode'], int(r['seed'])].append(r)
groups = defaultdict(dict)
for (p,n,m,s), runs in rows.items():
    assert sorted(int(r['rep']) for r in runs)==[0,1,2]
    counts = {tuple(int(r[k]) for k in ('hits','updates','decays','resets')) for r in runs}
    assert len(counts)==1
    h,u,d,z=counts.pop()
    groups[p,n,m][s] = (h/234, u/24000, st.median(int(r['ns']) for r in runs)/24000,d,z)
assert len(groups)==44
print("period,noise,mode,accuracy_pct,updates_per_output,median_ns_per_output,mean_decay_ops,mean_nodes_reset,delta_pp_vs_denseLeak,ci95_low,ci95_high,worst_seed_delta_pp")
for (p,n,m), data in sorted(groups.items()):
    assert set(data)==set(range(7100,7228))
    a,u,t,d,z=zip(*data.values())
    diff=[v[0]-groups[p,n,'denseLeak'][s][0] for s,v in data.items()]
    mu=st.mean(diff)
    err=1.96*st.stdev(diff)/len(diff)**0.5
    print(p,n,m,*(round(x,5) for x in (st.mean(a),st.mean(u),st.median(t),st.mean(d),st.mean(z),mu,mu-err,mu+err,min(diff))),sep=',')
