"""Cross-check the reimplementation against adapt43's public entry point."""
import json, sys, tempfile, csv, time
from pathlib import Path
sys.path.insert(0,str(Path.cwd()))
import adapt43
here = Path(__file__).resolve().parent
rows = json.loads((here/'cycles44.json').read_text())
keys = ['adaptive','online42','suffix']
with tempfile.TemporaryDirectory(dir=here) as path:
    d = Path(path)
    for f in ['fit.csv','frozen.json']:
        (d/f).symlink_to(Path.cwd()/'lab41'/f)
    with (d/'transfer.csv').open('w') as output:
        for i,source in enumerate(sorted((here/'private').glob('*/transfer.csv'))):
            lines = source.read_text().splitlines(True)
            output.writelines(lines if i == 0 else lines[1:])
    t = time.process_time()
    original = adapt43.evaluate(d)['counts']
    assert original['n'] == 1920
    for k in keys:
        assert original[k] == sum(x['hits'] for x in rows if x['method']==k)
    print(json.dumps(dict(verified=keys, counts=original, shared_cpu_ms=1000*(time.process_time()-t))))
