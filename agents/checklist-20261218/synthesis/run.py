"""Bounded NOEMA selector. No code generation or dynamic evaluation."""
import csv, itertools, json, math, sys, time

# A tuple defines a bounded grammar. A positive score selects p32.
SPACE = (9, 10, 13, 32)
RULES = tuple(sorted(itertools.product(
    (0.25, 0.5, 0.75, 1., 1.5, 2., 4.),
    (0., -0.25, 0.25, -1., 1.), (0., -0.5, 0.5)),
    key=lambda r: (sum(a != b for a,b in zip(r, (1,0,0))), r)))

def load(path, forbidden=()):
    by_file = {}
    seen = set()
    with open(path, newline='') as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != 'file i y p32 p64 m32 m64'.split():
            raise ValueError('columns')
        for row in reader:
            name = row['file']
            pos = int(row['i'])
            a, b, y = (int(row[k]) for k in ('p32','p64','y'))
            s, t = float(row['m32']), float(row['m64'])
            if not name or name in forbidden or pos < 0 or (name,pos) in seen:
                raise ValueError('empty, overlapping or duplicated file/position')
            seen.add((name,pos))
            if not (0 <= min(a,b,y) <= max(a,b,y) <= 255 and
                    math.isfinite(s) and math.isfinite(t) and math.isfinite(abs(s)+abs(t))):
                raise ValueError('bytes/margins')
            total, base, rows = by_file.setdefault(name, [0,0,[]])
            by_file[name][0] = total+1
            by_file[name][1] = base+int(b==y)
            if a != b:
                rows.append((s,t,abs(s)+abs(t),int(a in SPACE)-int(b in SPACE),
                             int(chr(a).isalnum() and a<128)-int(chr(b).isalnum() and b<128),
                             int(a==y)-int(b==y)))
    if not by_file:
        raise ValueError('empty')
    return by_file

def score(files, rule):
    if rule is None:
        return [0]*len(files)
    k,w,z = rule
    return [sum(g for s,t,q,u,v,g in rows if s-k*t+q*(w*u+z*v)>0)
            for _,_,rows in files]

def cost(files):
    return sum(len(f[2]) for f in files)

def run(train_path, test_path):
    start = time.perf_counter()
    data = load(train_path)
    names = sorted(data)
    if len(names)<2:
        raise ValueError('need at least two files')
    hold = set(names[::3])
    train = [data[n] for n in names if n not in hold]
    dev = [data[n] for n in names if n in hold]
    # Tie breaks use worst file and then fixed grammar order.
    def rank(r):
        g = score(train,r)
        return sum(g),min(g)
    rule = max(RULES,key=rank)
    g = score(dev,rule)
    h = score(dev,(1,0,0))
    margin = sum(g)-max(0,sum(h))
    accept = margin>=2 and min(g)>=0
    policy = rule if accept else None
    frozen = time.perf_counter()
    test = list(load(test_path,data).values())
    raw = score(test,rule)
    alt = score(test,(1,0,0))
    base = sum(f[1] for f in test)
    final = raw if policy else [0]*len(test)
    stop = time.perf_counter()
    return dict(files=[len(train),len(dev),len(test)],rules=len(RULES),candidate=rule,
                dev_edge=margin,accepted=accept,n=sum(f[0] for f in test),
                hits=dict(p64=base,larger=base+sum(alt),candidate=base+sum(raw),
                          deployed_sim=base+sum(final)),
                delta_hits=[sum(final),sum(final)-sum(alt)],
                worst_vs_p64=min(final),comparisons=[cost(train)*len(RULES)+2*cost(dev),
                                                    2*cost(test)],
                ms=[round(1000*(frozen-start),3),round(1000*(stop-frozen),3)])

if __name__=='__main__':
    print(json.dumps(run(*sys.argv[1:]),separators=(',',':')))
