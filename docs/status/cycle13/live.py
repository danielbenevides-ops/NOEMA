"""Run from the PR root on Linux with Python 3 and GCC."""
from pathlib import Path
import hashlib
import random
import resource
import subprocess
import tempfile
import time

base = Path("genesis/genesis.cpp").read_bytes()
if hashlib.sha256(base).hexdigest() != "575bc1d53e1d54c4d9f024e65185cfdacd0ba27bd0c135606934f55455277a50":
    raise ValueError("review changed Genesis source")
plan = Path("docs/status/cycle8/audit.cpp").read_text().split("template<bool prune> bool perfect")[0]
seeds = range(940001, 940013)
tasks = ["poly", "square", "xor"]
modes = ["original", "reuse", "raw", "plans"]


def build(directory, mode):
    # Keep reference held-out evaluation, RNG consumption and selection untouched.
    code = base.decode().replace("int main(){for(int seed=1;seed<=5;seed++){", """
int main(int argc, char** argv) {
    task=atoi(argv[1]);
    ofstream trace;
    if(argc==4) trace.open(argv[3],ios::binary);
    auto snapshot=[&](const vector<G>& pop){
        if(argc!=4) return;
        for(const auto& g:pop){
            trace.write((const char*)g.a.data(),24);
            trace.write((const char*)&g.score,sizeof(g.score));
        }
        if(!trace) abort();
    };
    for(int seed=940001;seed<=940012;++seed) {
        if(atoi(argv[2]) && atoi(argv[2])!=seed) continue;
""")
    code = code.replace("gen<2000&&p[0].score<512", "gen<64")
    code = code.replace("int target(", "int task; int target(").replace(
        "(x*y+x+y)&255", "(task==0?x*y+x+y:task==1?(x+y)*(x+y):((x*y)^(x+y)))&255")
    sort = "sort(p.begin(),p.end(),cmp);"
    code = code.replace(sort, "snapshot(p);" + sort + "snapshot(p);")
    code = code.split("cout<<seed")[0] + """
    cout<<seed<<" "<<initial<<" "<<p[0].score<<" "<<correct<<" "<<count<<" ";
    for(auto b:p[0].a) cout<<hex<<setw(2)<<setfill('0')<<int(b);
    cout<<dec<<endl;
    }
}
"""
    if mode != "original":
        flag = "true"
        code = plan + code.replace("g.score=0;", "g.score=0;auto q=compilePlan<" +
                                   flag + ">(Case{0,0,g.a});").replace(
            "run(g,x,y)", "(run<" + flag + ">(q,x,y)&255u)")
    if mode == "reuse":
        code = code.replace("auto score=[&](G&g){g.score=0;", """
        int hits=0;
        auto score=[&](G&g, const Plan* parent=nullptr){
        """).replace("for(auto [x,y]:train)", """
        if(parent && parent->first==q.first) {
            bool equal=true;
            for(int j=q.first;j<8;++j){
                auto a=parent->code[j], b=q.code[j];
                if(a.op!=b.op || a.dst!=b.dst || a.src!=b.src){equal=false; break;}
            }
            if(equal){++hits; return;} // g still carries the copied parent score
        }
        g.score=0;
        for(auto [x,y]:train)""")
        code = code.replace("for(int i=16;i<128;i++){p[i]=p[rng()%16];", """
        Plan parents[16];
        for(int k=0;k<16;++k) parents[k]=compilePlan<true>(Case{0,0,p[k].a});
        for(int i=16;i<128;i++){
            int k=rng()%16;
            p[i]=p[k];
        """).replace("score(p[i]);", "score(p[i], &parents[k]);")
        code = code.replace("int correct=0;", """
        if(argc==4) ofstream("hits") << hits;
        int correct=0;""")
    if mode in ("raw", "plans"):
        compile_q = "auto q=compilePlan<true>(Case{0,0,g.a});"
        key = "auto key=g.a;" if mode == "raw" else compile_q + """
            array<Byte,24> key;
            key.fill(255);
            for(int k=q.first;k<8;k++){
                auto a=q.code[k];
                key[3*k]=a.op; key[3*k+1]=a.dst; key[3*k+2]=a.src;
            }
        """
        code = code.replace("auto score=[&](G&g){g.score=0;" + compile_q, """
        struct Entry { array<Byte,24> key; int score, generation; };
        array<Entry,1024> table{};
        int hits=0, prior=0, calls=0;
        auto score=[&](G&g){
            int generation=calls<128?1:2+(calls-128)/112;
            ++calls;
        """ + key + """
            uint32_t hash=2166136261u;
            for(auto b:key) hash=(hash^b)*16777619u;
            auto& slot=table[hash%1024];
            if(slot.generation && slot.key==key){
                g.score=slot.score;
                ++hits;
                prior+=slot.generation<generation;
                return;
            }
            g.score=0;
        """ + (compile_q if mode == "raw" else ""))
        code = code.replace("};vector<G>p(128);", """
            slot={key,g.score,generation};
        };vector<G>p(128);""").replace("int correct=0;", """
        if(argc==4) ofstream("hits") << hits << " " << prior;
        int correct=0;""")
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
    reference = {}
    for i, task in enumerate(tasks):
        reference[task] = []
        for seed in seeds:
            for mode in modes:
                path = root / "pop"
                path.unlink(missing_ok=True)
                line = subprocess.check_output([executables[mode], str(i), str(seed), path], timeout=10, cwd=root)
                raw = path.read_bytes()
                if int(line.split()[4]) != 7168 or len(raw) != 65*2*128*28:
                    raise ValueError("incomplete trace")
                if mode == "original":
                    expected = raw
                    reference[task].append(line)
                    print("seed", task, *line.decode().split(), hashlib.sha256(raw).hexdigest(), flush=True)
                elif line != reference[task][-1] or raw != expected:
                    raise ValueError((task, mode, seed))
                if mode != "original":
                    stats = (root / "hits").read_text()
                    (root / "hits").unlink()
                    print("hits", task, seed, mode, stats)
    rng = random.Random(1307)
    for block in range(6):
        for i in rng.sample(range(3), 3):
            task = tasks[i]
            for mode in rng.sample(modes, len(modes)):
                before = cpu()
                start = time.perf_counter_ns()
                result = subprocess.check_output([executables[mode], str(i), "0"], timeout=15)
                elapsed = time.perf_counter_ns() - start
                used = cpu() - before
                if result != b"".join(reference[task]):
                    raise ValueError((block, task, mode))
                print("time", task, block, mode, elapsed, used, flush=True)
