import csv
import tempfile
from pathlib import Path
from run import gate, evaluate, read, DELAY, THRESHOLD

with tempfile.TemporaryDirectory() as tmp:
    path = Path(tmp) / 'test.csv'
    with path.open('w') as f:
        w = csv.writer(f)
        w.writerow('file i y p32 p64 m32 m64'.split())
        for i in reversed(range(800)):
            w.writerow(['a', i, i%128, i%128, i%128, 0, 0])
    src = read(path)
    assert evaluate(src,'clean')['fpr'] == 0
    stale = evaluate(src,'stale')
    assert stale['gated'] > stale['main'] and stale['gated'] > stale['shifted']
    assert evaluate(src,'shared')['gain_pp'] == 0
    assert list(gate([(0,0,1)]*40)).index(True) == DELAY+THRESHOLD-1
    print('OK',stale)
