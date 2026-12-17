"""Check two-way ordering, including the binary64 compatibility boundary."""
from pathlib import Path
from language.noema_lang import Mind


def main():
    m = Mind(Path(__file__).with_name('rank.noe').read_text())
    states = [(w,n,f) for n in range(33) for w in range(n+1) for f in (0,1)]
    pairs = ties = split = changed = 0
    first = None
    for a,n,f in states:
        m.sense('wins_a', a)
        m.sense('n_a', n)
        m.sense('flag_a', f)
        p = (a+1)/(n+2)
        for b,k,g in states:
            m.sense('wins_b', b)
            m.sense('n_b', k)
            m.sense('flag_b', g)
            margin = m.get('margin')
            if margin != 20*((a+1)*(k+2)-(b+1)*(n+2))-3*(f-g)*(n+2)*(k+2):
                raise AssertionError('margin')
            q = (b+1)/(k+2)
            va, vb = not f or m.get('gate_a') >= 0, not g or m.get('gate_b') >= 0
            if (va,vb) != (not f or p>=.65, not g or q>=.65):
                raise AssertionError('gate')
            x,y = p-.15*f,q-.15*g
            pairs += 1
            ties += margin == 0
            split += margin == 0 and x != y
            if va == vb and (margin >= 0) != (x >= y):
                changed += 1
                if first is None:
                    first = ((a,n,f),(b,k,g),x,y)
    print(dict(pairs=pairs,ties=ties,split=split,changed=changed,first=first))


if __name__ == '__main__':
    main()
