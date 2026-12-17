"""Paired in-memory suffix intervention on cycles44.run; fixed native CSV predictions."""
import hashlib
import inspect
import json
from collections import defaultdict, Counter
from pathlib import Path
import subprocess
import sys
import cycles44

def instrument():
    source = inspect.getsource(cycles44.run)
    def insert(before, replacement, expected=1):
        nonlocal source
        assert source.count(before) == expected
        source = source.replace(before, replacement)
    insert('            base = choose', '''            saved, label = data, y
            if mutate:
                data = data[:i] + data[i:].translate(flip)
                y ^= 255
                assert saved[i] != y and data[i] == y
            base = choose''')
    insert('                    for j,c in enumerate(candidates):', '''                    y = label
                    for j,c in enumerate(candidates):''')
    insert('            assert data[i] == y', '''            trace.append(pred)
            data, y = saved, label
            assert data[i] == y''')
    env = dict(vars(cycles44), flip=bytes(255-i for i in range(256)))
    exec(compile(source, '<instrumented cycles44.run>', 'exec'), env)
    return env

def check(mode):
    env = instrument()
    if mode == 'suffix':
        # Only keys queried by any test position can affect a lookup.
        # Filter seed keys, not online writes. Keep all values and tie order.
        keys = set()
        for csv in (cycles44.here/'private').glob('*/transfer.csv'):
            data = None
            for path, i, *_ in cycles44.read(csv):
                if data is None:
                    data = Path(path).read_bytes()
                keys.update(data[i-k:i] for k in range(2,19))
        def filtered(bank, data, t):
            for k in range(2, min(t,18)+1):
                key = data[t-k:t]
                if key in keys:
                    bank[key][data[t]] += 1
        env['recall'] = filtered
    traces = []
    hits = []
    for mutate in (False, True):
        env.update(mutate=mutate, trace=[])
        votes = defaultdict(Counter)
        for cycle in range(4):
            result = env['run'](mode, cycle, votes)
            if not mutate:
                hits.append(result['hits'])
        assert len(env['trace']) == 1920
        traces.append(env['trace'])
    changed = sum(a != b for a,b in zip(*traces))
    return dict(mode=mode, hits=hits, suffix_seed_filtered=(mode=="suffix"), paired=len(traces[0]), changed=changed)

if __name__ == '__main__':
    if len(sys.argv)>1:
        print(json.dumps(check(sys.argv[1])))
    else:
        records = [json.loads(subprocess.check_output(
            [sys.executable, '-B', __file__, mode], text=True))
            for mode in ('online42','suffix','cold','warm')]
        print(json.dumps(dict(csv_predictions_fixed=True,
            cycles_sha256=hashlib.sha256(Path(cycles44.__file__).read_bytes()).hexdigest(),
            mutation='xor 255 from i inclusive and label until vote update or scoring',
            records=records)))
        assert not any(r['changed'] for r in records)
