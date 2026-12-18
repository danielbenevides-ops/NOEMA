import csv,tempfile,run
from pathlib import Path

def dataset(p,names,reverse=''):
    with p.open('w') as f:
        w=csv.writer(f)
        w.writerow('file i y p32 p64 m32 m64'.split())
        for name in names:
            for i in range(666):
                a,b=(32,65) if i%2 else (65,32)
                w.writerow([name,i,65 if name in reverse else 32,a,b,1,1])

with tempfile.TemporaryDirectory() as d:
    f,t=Path(d)/'fit.csv',Path(d)/'test.csv'
    dataset(f,'abcdef')
    dataset(t,'gh')
    a=run.run(f,t)
    print(a)
    assert a['accepted'] and a['hits']['deployed_sim']==a['n']
    dataset(t,'gh','gh')
    b=run.run(f,t)
    assert a['candidate']==b['candidate'] and b['accepted'] and b['hits']['deployed_sim']==0
    dataset(f,'abcdef','ad')
    c=run.run(f,t)
    assert not c['accepted'] and c['delta_hits'][0]==0
    dataset(t,'a')
    try:run.run(f,t)
    except ValueError:pass
    else:raise AssertionError
    print('PASS')
