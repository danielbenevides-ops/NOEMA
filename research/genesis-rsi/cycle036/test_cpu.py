"""Compile the kernel as sequential C++ and compare to the real recursive interpreter."""
import subprocess
import tempfile
from pathlib import Path
import engine as e
import numpy as np

root = Path(__file__).resolve().parent.parent
library = e.tables(root/"cycle025/archive.txt")
source = (root/"cycle028/trial.cpp").read_text().split("int main(")[0]
source = source.replace("int target(int x,int y)", "int target(unsigned x,unsigned y)")
source += """
#define __global__
struct Dim {int x;};
Dim blockIdx{0}, blockDim{256}, threadIdx{0};
""" + e.KERNEL + """
int main(){
    ifstream f("cycle025/archive.txt");
    int n; string h;
    while (f>>n>>h) {
        arity.push_back(n);
        array<unsigned char,24> a;
        for (int j=0;j<24;j++) a[j]=stoi(h.substr(2*j,2),nullptr,16);
        archive.push_back(a);
    }
    static unsigned char table[12][65536], out[65536];
    static unsigned short keys[65536];
    cin.read((char*)table,sizeof(table));
    for (int i=0;i<65536;i++) keys[i]=i;
    for (task=0;task<14;task++)
        for (int i:keys) cout.put(target(i>>8,i&255));
    for (int j=0;j<12;j++)
        for (int i:keys)
            if (table[j][i]!=eval(archive[j],i>>8,i&255,arity[j])) return 1;
    library=1;
    G g;
    while(cin.read((char*)g.a.data(),24)){
        for(int i:keys){
            blockIdx.x=i/256; threadIdx.x=i%256;
            evaluate(g.a.data(),table[0],keys,out,65536,65536);
            if(out[i]!=run(g,i>>8,i&255)) return 2;
        }
    }
}
"""
with tempfile.TemporaryDirectory() as d:
    exe = Path(d)/"test"
    subprocess.run(["g++","-O3","-std=c++17","-x","c++","-","-o",exe],
                   input=source.encode(), check=True)
    genomes = np.random.default_rng(36).integers(256,size=(32,24),dtype=np.uint8)
    raw = subprocess.check_output([exe],cwd=root,input=library.tobytes()+genomes.tobytes())
    assert raw == b"".join(e.targets(t,e.GRID).tobytes() for t in range(14))
assert len({e.partition(s,i) for s in range(3) for i in range(1400)}) == 4200
cpu = lambda pop, keys: np.stack([e.reference(g,keys,library) for g in pop])
assert e.evolve(40001,0,cpu,library,lambda:True) is None
r = e.evolve(40001,0,cpu,library,lambda:False,32,3)
assert r == e.evolve(40001,0,cpu,library,lambda:False,32,3)
print("PASS 14 targets, 12 tables, 32 genomes x 65536 pairs, partition, stop, repeat")

# Test local dispatch without importing the SDK or touching a cloud resource.
import ast
from unittest.mock import Mock
import time
import uuid
node = next(n for n in ast.parse((root/"cycle036/night.py").read_text()).body
            if isinstance(n, ast.FunctionDef) and n.name=="main")
node.decorator_list = []
context = dict(worker=Mock(), uuid=uuid, time=time, print=Mock())
exec(compile(ast.Module(body=[node],type_ignores=[]),"night.py","exec"),context)
for args in [(), (60,False), (481,True), (0,True)]:
    try:
        context["main"](*args)
    except ValueError:
        continue
    raise AssertionError("unsafe launch")
dispatch = context["worker"].spawn
dispatch.assert_not_called()
context["main"](10,True)
calls = [c.args for c in dispatch.call_args_list]
assert [a[0] for a in calls]==[0,1,2] and len({a[1:] for a in calls})==1
print("PASS mocked launch, 3 shards, shared deadline, explicit opt-in")
