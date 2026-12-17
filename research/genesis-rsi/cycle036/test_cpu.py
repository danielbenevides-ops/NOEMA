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
#include <barrier>
std::barrier sync_block(256);
#define __syncthreads() sync_block.arrive_and_wait()
#define __shared__ static
#define __device__
#define __global__
struct Dim {int x;};
Dim blockIdx{0}, blockDim{256}; thread_local Dim threadIdx{0};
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
    unsigned char dna[3*24]={}, goal[256]={};
    unsigned short losses[3]={}, inputs[256]={};
    // op 3 copies register 0 onto itself, yielding the high input byte.
    for (int j=0;j<72;j+=3) dna[j]=3;
    for (int b=0;b<3;b++) {
        blockIdx.x=b;
        int expected=0;
        for(int t=0;t<256;t++){
            inputs[t]=(b==0 ? 65535 : b==1 ? 0 : t*256);
            goal[t]=b==1 ? 255 : b==2 ? 120 : 0;
            expected+=abs((inputs[t]>>8)-int(goal[t]));
        }
        vector<thread> lanes;
        for(int t=0;t<256;t++) lanes.emplace_back([&,t]{
            threadIdx.x=t;
            score256(dna,table[0],inputs,goal,losses);
        });
        for(auto& lane:lanes) lane.join();
        if(losses[b]!=expected) return 3;
    }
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
    subprocess.run(["g++","-O3","-std=c++20","-pthread","-x","c++","-","-o",exe],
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

def prepare(keys, goal):
    def score(pop):
        sizes.append(len(pop))
        return np.abs(cpu(pop,keys).astype(np.int16)-goal).sum(axis=1).astype(np.uint16)
    return score


for task in range(14):
    sizes = []
    args = 40001+task, task, cpu, library, lambda:False, 32, 5
    original = e.evolve(*args)
    cached = e.evolve(*args, prepare=prepare)
    assert original.pop("scored") == 32*original["generations"]
    assert cached.pop("scored") == sum(sizes)
    assert original == cached
    assert sizes == [32]+[28]*(original["generations"]-1)
print("PASS fused reduction, both signs, max loss, elite reuse and 14 trajectories")

import launch
import sys
from unittest.mock import Mock

launch.main([])
for args in [[], ["--minutes","481"], ["--workers","4"], ["--budget-cents","1"]]:
    try:
        launch.main(["--confirm-paid", *args])
    except ValueError:
        continue
    raise AssertionError("unsafe launch")
assert "night" not in sys.modules
assert launch.estimate_cents(480,3)==1451
worker = Mock()
worker.spawn.return_value.get.return_value = {"completed":1}
launch.dispatch(worker, 1, 3)
calls = [c.args for c in worker.spawn.call_args_list]
assert [a[0] for a in calls]==[0,1,2] and len({a[1:] for a in calls})==1
for failure in ("spawn","stalled","get"):
    worker = Mock()
    first, second = Mock(), Mock()
    first.get.return_value = {"completed":140, "stalled":failure=="stalled"}
    second.get.return_value = {"completed":1}
    if failure=="get":
        second.get.side_effect = RuntimeError("simulated failure")
    worker.spawn.side_effect = [first, RuntimeError("spawn") if failure=="spawn" else second]
    try:
        launch.dispatch(worker, 1, 2)
    except RuntimeError:
        first.cancel.assert_called_once_with(terminate_containers=True)
    else:
        raise AssertionError("failed to stop group")
print("PASS offline controls, common deadline, cancellation on failure or stagnation")
