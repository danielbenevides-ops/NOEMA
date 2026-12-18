"""Offline audit of public aggregate records, without Oracle dependencies."""
from pathlib import Path
import json

root = Path(__file__).resolve().parent
def read(name):
    return json.loads((root/(name+'.json')).read_text())

def check(rows, modes, rotations):
    assert len(rows) == 4*rotations*len(modes)
    keys = set()
    for r in rows:
        offset = r.get('offset',0)
        step = r.get('step',r['cycle'])
        assert 0 <= offset < rotations and 0 <= step < 4
        assert (step+offset)%4 == r['cycle']
        assert r['method'] in modes and r['n'] == 480
        assert set(r['by_family']) == {'grid','stack','events'}
        assert all(0 <= h <= 160 for h in r['by_family'].values())
        assert sum(r['by_family'].values()) == r['hits']
        assert min(r['wall_ms'],r['cpu_ms']) >= 0
        keys.add((offset,step,r['method']))
    assert len(keys) == len(rows)
    return {m:sum(r['hits'] for r in rows if r['method']==m) for m in modes}

def main():
    pilot = check(read('cycles44'), ['online42','suffix','adaptive','cold','warm'], 1)
    ref = read('reference44')
    for name in ref['verified']:
        assert ref['counts'][name] == pilot[name]
    restart = read('restart44')
    assert restart['counters_identical'] and sum(restart['warm_hits']) == pilot['warm']
    assert restart['replay_hits'] == restart['warm_hits'][-1]
    assert all(r['changed'] == 0 and r['paired'] == 1920 for r in read('prefix44')['records'])
    print('pilot',pilot)
    for key, rows, manifest in [('replica',read('replica44'),read('replica_manifest')),
                                ('shift',read('shift44')['rows'],read('shift44')['manifest'])]:
        totals = check(rows,['fixed','cold','reset','warm'],4)
        assert manifest['n'] == 1920
        print(key,totals)
        for m in ('warm','reset','fixed'):
            items = [r for r in rows if r['method']==m]
            wall = manifest['seconds'] + sum(r['wall_ms'] for r in items)/4000
            print(m, 'accuracy %',round(totals[m]/76.8,3),'seconds per order',round(wall,4))
    q = read('selective44')
    assert sum(q['block_confusion'].values()) == q['total']['blocks']
    assert q['total']['positions'] == 1920
    print('aggregate checks OK')

if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    main()
