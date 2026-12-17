"""Deterministic graph corpus. Compare live reads and full recomputation."""
import random
from language.noema_lang import Mind
from research.noe.preview import Program
from research.noe.probe import load_compiler


def run():
    rng = random.Random(21002)
    compiler = load_compiler()
    outputs = 0
    for case in range(10000):
        source = ['sense v0 = 0','sense v1 = 0']
        # One factor is a small literal, bounding all intermediates by induction.
        recipe = []
        for i in range(2,12):
            a = rng.randrange(i)
            b = rng.randrange(4)
            op = rng.randrange(3)
            if op < 2:
                b = rng.randrange(i)
            recipe.append((a,b,op))
            rhs = str(b) if op == 2 else f'v{b}'
            symbol = '+-*'[op]
            source.append(f'derive v{i} = v{a} {symbol} {rhs}')
        code = '\n'.join(source)
        m = Mind(code)
        p = Program(code)
        _, ir = compiler(code)
        for i, (a,b,op) in enumerate(recipe,2):
            deps = sorted({a,b}) if op < 2 else [a]
            if ir[i][2] != deps:
                raise AssertionError((case, i, 'deps'))
        state = [0,0]
        for index, value in [(0,case%19),(1,-7),(1,-7),(0,1),(1,3)]:
            state[index] = value
            m.sense(f'v{index}',value)
            v = state[:]
            for a,b,op in recipe:
                if op == 0:
                    v.append(v[a]+v[b])
                elif op == 1:
                    v.append(v[a]-v[b])
                else:
                    v.append(v[a]*b)
            snapshot = p.run(v0=state[0], v1=state[1])
            for i in [11, rng.randrange(2,12)]:
                name = f'v{i}'
                if m.get(name) != v[i] or snapshot[name] != v[i]:
                    raise AssertionError((case, name, state))
                outputs += 1
    print('graphs',case+1,'checked_reads',outputs,'seed',21002)


if __name__ == '__main__':
    run()
