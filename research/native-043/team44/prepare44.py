"""Run from NOEMA 0.43 root. Only private, temporary evaluator outputs."""
import csv, json, random, subprocess, tempfile, time, os, hashlib
from pathlib import Path

ROOT = Path.cwd()
HERE = Path(__file__).resolve().parent
def sample(family, cycle):
    rng = random.Random(884400 + cycle)
    text = ''
    while len(text) < 704:
        a,b,c = [rng.randrange(10) for _ in range(3)]
        if family == 'grid':
            text += f'{a},{b},{(a+b)%10},{c},{a*b+c}\n'
        elif family == 'stack':
            text += '('*(a+1) + '['*b + str(c) + ']'*b + ')'*(a+1) + '\n'
        else:
            text += f'node/{a}/' + ('ON' if b>4 else 'OFF') + f' -> {c}:{(a+c)%4}\n'
    return text[:704]

def main():
    start = time.perf_counter()
    output = HERE/'private'
    output.mkdir(mode=0o700, exist_ok=False)
    files = []
    for cycle in range(4):
        for family in ('grid','stack','events'):
            path = output/f'{family}.{cycle}'
            path.write_text(sample(family,cycle))
            files.append(str(path.relative_to(ROOT)))
    predictions = []
    epochs = []
    with tempfile.TemporaryDirectory(dir=output) as tmp:
        for scale in ('scale39','scale40'):
            folder = ROOT/scale
            work = Path(tmp)/scale
            work.mkdir()
            (work/'data').symlink_to(folder/'data')
            # Training publishes by rename. Open a fixed inode via a private hardlink.
            os.link(folder/'best',work/'best')
            source = (folder/'evaluate.c').read_text()
            src = source.replace('>=32','>=64').replace('if(u++>=64){','if(u++>=64 && (u-65)%4==0){')
            src = src.replace('n++;hits+=p==ch;base+=b==ch;', '''int q=p==0?1:0;
    for(int a=0;a<C;a++)if(a!=p && z[a]>z[q])q=a;
    printf("%d,%d,%d,%d,%.8g\\n",k,u-1,ch,p,z[p]-z[q]);''')
            src = src.split('printf("n=%d')[0]+'return 0;}'
            (work/'emit.c').write_text(src)
            subprocess.run(['gcc','-O3','-mcpu=native','-I'+str(folder),'emit.c','-lm','-o','emit'],check=True,cwd=work)
            rows = subprocess.check_output(['./emit']+[str(ROOT/f) for f in files],cwd=work,text=True).splitlines()
            epochs.append(rows.pop(0).split()[0])
            predictions.append([r.split(',') for r in rows])
    assert len(predictions[0]) == len(predictions[1]) == 1920
    for i,file in enumerate(files,1):
        folder = output/Path(file).name.replace('.', '-')
        folder.mkdir()
        for name in ('fit.csv','frozen.json'):
            (folder/name).symlink_to(ROOT/'lab41'/name)
        with (folder/'transfer.csv').open('w') as stream:
            writer = csv.writer(stream)
            writer.writerow('file i y p32 p64 m32 m64'.split())
            for a,b in zip(*predictions):
                assert a[:3] == b[:3]
                if int(a[0]) == i:
                    writer.writerow([file,*a[1:4],b[3],a[4],b[4]])
    print(json.dumps(dict(epochs=epochs,seconds=time.perf_counter()-start,n=1920,
        sources={k:hashlib.sha256(Path(k).read_bytes()).hexdigest() for k in
        ['adapt43.py','online42.py','meta41.py','scale39/evaluate.c','scale40/evaluate.c']})))

if __name__ == '__main__':
    main()
