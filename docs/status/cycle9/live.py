"""Run from the PR root on Linux with Python 3 and GCC."""
from pathlib import Path
import hashlib
import sys
import random
import resource
import subprocess
import tempfile
import time

base = Path("genesis/genesis.cpp").read_bytes()
if hashlib.sha256(base).hexdigest() != "575bc1d53e1d54c4d9f024e65185cfdacd0ba27bd0c135606934f55455277a50":
    raise ValueError("review changed Genesis source")
plan = Path("docs/status/cycle8/audit.cpp").read_text().split("template<bool prune> bool perfect")[0]
seeds = [*range(1, 6), *range(101, 111)]
if sys.argv[1:] == ["--omit105"]:
    seeds.remove(105)
elif sys.argv[1:]:
    raise ValueError("expected no arguments or --omit105")
modes = ["original", "full", "pruned"]


def build(directory, mode):
    # Keep reference held-out evaluation, RNG consumption and selection untouched.
    code = base.decode().replace("int main(){for(int seed=1;seed<=5;seed++){", """
int main(int argc, char** argv) {
    ofstream trace;
    if(argc==3) trace.open(argv[2],ios::binary);
    auto snapshot=[&](const vector<G>& pop){
        if(argc!=3) return;
        for(const auto& g:pop){
            trace.write((const char*)g.a.data(),24);
            trace.write((const char*)&g.score,sizeof(g.score));
        }
        if(!trace) abort();
    };
    for(int seed : {1,2,3,4,5,101,102,103,104,105,106,107,108,109,110}) {
        if(atoi(argv[1]) && atoi(argv[1])!=seed) continue;
""")
    code = code.replace("104,105,106", "104,106") if 105 not in seeds else code
    sort = "sort(p.begin(),p.end(),cmp);"
    code = code.replace(sort, "snapshot(p);" + sort + "snapshot(p);")
    code = code.split("cout<<seed")[0] + """
    cout<<seed<<" "<<initial<<" "<<p[0].score<<" "<<correct<<" "<<count<<endl;
    }
}
"""
    if mode != "original":
        flag = "true" if mode == "pruned" else "false"
        code = plan + code.replace("g.score=0;", "g.score=0;auto q=compilePlan<" +
                                   flag + ">(Case{0,0,g.a});").replace(
            "run(g,x,y)", "(run<" + flag + ">(q,x,y)&255u)")
    exe = directory / mode
    subprocess.run(["g++", "-O3", "-std=c++17", "-x", "c++", "-", "-o", exe],
                   input=code.encode(), timeout=45, check=True)
    return exe


def cpu():
    u = resource.getrusage(resource.RUSAGE_CHILDREN)
    return round(1e6 * (u.ru_utime + u.ru_stime))


with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    executables = {m: build(root, m) for m in modes}
    reference = []
    for seed in seeds:
        for mode in modes:
            path = root / "pop"
            path.unlink(missing_ok=True)
            line = subprocess.check_output([executables[mode], str(seed), path], timeout=10)
            n, initial, final, held, count = map(int, line.split())
            raw = path.read_bytes()
            if n != seed or count % 112 or len(raw) != (1+count//112)*2*128*28:
                raise ValueError("incomplete trace")
            if mode == "original":
                expected = raw
                reference.append(line)
                print("seed", *line.decode().split(), hashlib.sha256(raw).hexdigest(), flush=True)
            elif line != reference[-1] or raw != expected:
                raise ValueError((mode, seed))
    if sum(int(line.split()[-1]) for line in reference[:5]) != 58912:
        raise ValueError("historical count")
    rng = random.Random(907)
    for block in range(10):
        for mode in rng.sample(modes, len(modes)):
            before = cpu()
            start = time.perf_counter_ns()
            result = subprocess.check_output([executables[mode], "0"], timeout=15)
            elapsed = time.perf_counter_ns() - start
            used = cpu() - before
            if result != b"".join(reference):
                raise ValueError((block, mode))
            print("time", block, mode, elapsed, used, flush=True)
