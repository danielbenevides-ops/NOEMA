from v2 import flags,score,periodic
from run import evaluate
for d in (7,15,26,32):
    assert list(flags(tuple(range(d))*2))[d+5]
assert not any(flags(tuple(range(33))*2))
for d in (2,3,128):
    for m in ('clean','stale','shared'):
        x = score(periodic(d),m)
        assert x['v1'] == evaluate(periodic(d),m)['gated']
        print(d,m,x)
        if d == 2:
            assert x['coverage']==100 and x['fpr']==0
        if d == 3 and m=='clean':
            assert x['coverage']<2
