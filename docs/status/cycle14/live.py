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
seeds = range(950001, 950013)
tasks = ["poly", "square", "xor"]
modes = ["original", "d256", "d1024", "d4096", "fifo", "lru", "victim"]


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
    for(int seed=950001;seed<=950012;++seed) {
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
        compile_q = "auto q=compilePlan<true>(Case{0,0,g.a});"
        key = compile_q + """
            array<Byte,24> key;
            key.fill(255);
            for(int k=q.first;k<8;k++){
                auto a=q.code[k];
                key[3*k]=a.op; key[3*k+1]=a.dst; key[3*k+2]=a.src;
            }
        """
        capacity = int(mode[1:]) if mode.startswith("d") else 1024
        lookup = """
            auto& slot=table[hash%table.size()];
            if(slot.generation && slot.key==key) {
                ++hits; g.score=slot.score; return;
            }
        """
        if mode in ("fifo", "lru"):
            lookup = """
            auto& a=table[2*(hash%512)];
            auto& b=table[2*(hash%512)+1];
            if(a.generation && a.key==key){
                ++hits; g.score=a.score; return;
            }
            if(b.generation && b.key==key){
                ++hits; ++secondary; g.score=b.score;
                PROMOTE
                return;
            }
            b=a;
            auto& slot=a;
            """.replace("PROMOTE", "swap(a,b);" if mode=="lru" else "")
        elif mode=="victim":
            lookup = """
            auto& slot=table[hash%256];
            if(slot.generation && slot.key==key){
                ++hits; g.score=slot.score; return;
            }
            auto& victim=table[256+(hash>>8)%768];
            if(victim.generation && victim.key==key){
                ++hits; ++secondary; g.score=victim.score;
                victim.generation=0;
                if(slot.generation) table[256+(hashKey(slot.key)>>8)%768]=slot;
                slot={key,g.score,generation};
                return;
            }
            if(slot.generation) table[256+(hashKey(slot.key)>>8)%768]=slot;
            """
        code = code.replace("auto score=[&](G&g){g.score=0;" + compile_q, """
        struct Entry { array<Byte,24> key; int score, generation; };
        static_assert(sizeof(Entry)==32);
        array<Entry,""" + str(capacity) + """> table{};
        int hits=0, secondary=0, calls=0;
        auto score=[&](G&g){
            int generation=calls<128?1:2+(calls-128)/112;
            ++calls;
        """ + key + """
            auto hashKey=[](const auto& bytes){
                uint32_t h=2166136261u;
                for(auto b:bytes) h=(h^b)*16777619u;
                return h;
            };
            auto hash=hashKey(key);
        """ + lookup + "g.score=0;")
        code = code.replace("};vector<G>p(128);", """
            slot={key,g.score,generation};
        };vector<G>p(128);""").replace("int correct=0;", """
        if(argc==4) ofstream("hits") << hits << " " << secondary;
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
    rng = random.Random(1407)
    for block in range(6):
        for i in rng.sample(range(3), 3):
            task = tasks[i]
            for mode in rng.sample(modes[1:], len(modes)-1):
                before = cpu()
                start = time.perf_counter_ns()
                result = subprocess.check_output([executables[mode], str(i), "0"], timeout=15)
                elapsed = time.perf_counter_ns() - start
                used = cpu() - before
                if result != b"".join(reference[task]):
                    raise ValueError((block, task, mode))
                print("time", task, block, mode, elapsed, used, flush=True)
