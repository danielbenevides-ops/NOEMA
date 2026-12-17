import random
import subprocess
import tempfile
import unittest
from fractions import Fraction
from pathlib import Path

from research.noe.preview import LIMIT, Program
from research.noe.probe import load_compiler

ROOT = Path(__file__).parent


def native(code, rows):
    data = ''.join(' '.join(map(str, row)) + '\n' for row in rows)
    with tempfile.TemporaryDirectory() as tmp:
        exe = str(Path(tmp) / 'fixture')
        subprocess.run(['g++', '-std=c++17', '-O2', '-x', 'c++', '-', '-o', exe],
                       input=code, text=True, check=True, timeout=30)
        out = subprocess.run([exe], input=data, text=True, capture_output=True,
                             check=True, timeout=15).stdout
    return [line.split() for line in out.splitlines()]


def oracle(row):
    scores, eligible, flags = [], [], []
    for w, n, f in zip(row[::3], row[1::3], row[2::3]):
        p = Fraction(w + 1, n + 2)
        if not f or p >= Fraction(13, 20):
            eligible.append(len(scores))
        scores.append(p - f * Fraction(3, 20))
        flags.append(f)
    return max(eligible or range(3), key=scores.__getitem__), int(all(flags))


class PreviewTests(unittest.TestCase):
    def test_decisions(self):
        p = Program((ROOT / 'choose.noe').read_text())
        rng = random.Random(2121)
        rows = [(0,0,0)*3, (0,2,1)*3, (12,18,1,0,0,0,1,2,0)]
        for _ in range(10000):
            row = []
            for j in range(3):
                n = rng.randrange(33)
                row.extend((rng.randrange(n+1), n, rng.randrange(2)))
            rows.append(row)
        out = native(p.cpp(['choice','review']), rows)
        self.assertEqual(len(out), len(rows))
        for row, result in zip(rows, out):
            v = p.run(**dict(zip(p.inputs, row)))
            expected = oracle(row)
            self.assertEqual((v['choice'], v['review']), expected)
            self.assertEqual(tuple(map(int, result)), expected)

    def test_bounds(self):
        rows = [[-LIMIT], [LIMIT-1], [0], [-1], [1]]
        for expr in ['x + 1','x - 1','x * 2','0 if x == 9223372036854775807 else x + 1']:
            p = Program('sense x = 0\nderive y = ' + expr)
            expected = []
            for x, in rows:
                try:
                    expected.append([str(p.run(x=x)['y'])])
                except OverflowError:
                    expected.append(['overflow'])
            self.assertEqual(native(p.cpp(['y']), rows), expected)
        self.assertEqual(p.run(x=LIMIT-1)['y'], 0)
        with self.assertRaises(OverflowError):
            p.run(x=LIMIT)

    def test_reject(self):
        for line in ['derive x = 1 if a else 0','derive x = a + (a > 0)',
                     'sense b = 9223372036854775808', 'derive x = z',
                     'sense a = 2', 'derive two words = 1', 'derive x = fn(a)']:
            with self.assertRaises((ValueError, OverflowError, TypeError)):
                Program('sense a = 0\n' + line)

    def test_original_native_rank(self):
        source = (ROOT / 'rank.noe').read_text()
        code, ir = load_compiler()(source)
        names = [s.split()[1] for s in source.splitlines()]
        self.assertEqual(len(names), len(ir))
        code += '\nint main(){ init(); long long x; while(cin>>x){update(0,x);'
        code += 'for(int i=1;i<6;i++){if(!(cin>>x))return 2;update(i,x);}'
        code += f'cout<<v[{names.index("margin")}]<<endl;}}}}'
        rng = random.Random(2101)
        rows, answers = [], []
        for _ in range(4096):
            n, m = rng.randrange(33), rng.randrange(33)
            a,b,f,g = rng.randrange(n+1),rng.randrange(m+1),rng.randrange(2),rng.randrange(2)
            rows.append([a,n,f,b,m,g])
            answers.append([str(20*((a+1)*(m+2)-(b+1)*(n+2))-3*(f-g)*(n+2)*(m+2))])
        self.assertEqual(native(code,rows), answers)
