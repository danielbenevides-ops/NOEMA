import contextlib
import csv
import io
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import run


def write(folder, name, cases):
    f = Path(folder) / name
    with f.open('w', newline='') as output:
        w = csv.writer(output)
        w.writerow('file i y p32 p64 m32 m64'.split())
        for key, n, y in cases:
            for i in reversed(range(n)):
                w.writerow([key, i, y, 1, 2, 1.0, 0.2])
    return f


with TemporaryDirectory() as folder:
    fit = write(folder, 'fit', [('fit', 1, 2)])
    test = write(folder, 'test', [('A', 8, 1), ('B', 8, 2)])
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        run.main(fit, test)
    hits = json.loads(buf.getvalue())['hits']
    assert hits['novel'] == [8, 15, 8, 14, 7]
    assert hits['AA'][-1] == 16 and hits['ABA'][-1] == 14
    assert hits['AB'][-1] == 1
    try:
        run.main(test, test)
    except ValueError:
        pass
    else:
        raise AssertionError('overlap accepted')
bank = run.OrderedDict()
run.score([(i % 255, i // 255 + 1, False, 0) for i in range(1000)], bank, True)
assert len(bank) == run.LIMIT
assert run.score([(1, 2, True, 1)], run.OrderedDict(), True) == 0
print('OK')
