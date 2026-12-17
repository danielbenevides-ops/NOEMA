"""Run from research/genesis-rsi. Writes measurements to stdout."""
import hashlib, json, os, platform, subprocess as sp, tempfile, time
from pathlib import Path
from statistics import median

src = Path("cycle028/trial.cpp").read_text().replace("int target(int x,int y)", "int target(unsigned x,unsigned y)")
assert "int target(unsigned x,unsigned y)" in src
code = """
// Only the low byte reaches the output. Table entries are pure, bounded functions.
static unsigned char lut[12][65536];
static unsigned long long costs[12];
static void prepare(){
    if(archive.size()!=12) abort();
    for(int j=0;j<12;j++){
        if(arity[j]<0 || arity[j]>j) abort();
        work=0;
        for(unsigned k=0;k<65536;k++)
            lut[j][k]=eval(archive[j],k>>8,k&255,arity[j]);
        costs[j]=work/65536;
    }
    work=0;
}
"""
start = src.index("default:r[d]=eval")
end = src.index("break;",start)
fast = (src[:src.index("unsigned eval")] +
        "static unsigned char lut[12][65536]; static unsigned long long costs[12];\n" +
        src[src.index("unsigned eval"):start] +
        "default:work+=costs[op-6];r[d]=lut[op-6][((r[d]&255)<<8)|(r[v]&255)];" +
        src[end:])
fast = fast.replace("int main(",code[code.index("static void prepare"):]+ "int main(").replace("for(char c:string(argv[5]))","prepare();for(char c:string(argv[5]))")
assert fast.count("prepare();")==1
assert len(Path("cycle025/archive.txt").read_text().splitlines())==12
# The references of each library entry point only to earlier entries.
cpu = min(os.sched_getaffinity(0))
os.sched_setaffinity(0,{cpu})
rows=[]
with tempfile.TemporaryDirectory() as d:
    for name, body in [("base",src),("lut",fast)]:
        sp.run(["g++","-O3","-std=c++17","-x","c++","-","-o",d+"/"+name],input=body.encode(),check=True)
    for rep in range(5):
        for task in range(14):
            times={}
            outputs=[]
            for key in (["base","lut"] if (rep+task)%2 else ["lut","base"]):
                args=[d+"/"+key,"16","3","24",str(task),"",*map(str,range(39001,39033))]
                t=time.perf_counter_ns()
                raw=sp.check_output(args)
                times[key]=(time.perf_counter_ns()-t)/1e9
                outputs.append(raw)
            if outputs[0]!=outputs[1] or len(raw.splitlines())!=32:
                raise RuntimeError("Output mismatch")
            rows.append(dict(task=task,rep=rep,seconds=times,sha256=hashlib.sha256(raw).hexdigest(),
                solved=sum(line.split()[4]==b"65536" for line in raw.splitlines())))
for task in range(14):
    assert len({r["sha256"] for r in rows if r["task"]==task})==1
totals=[{k:sum(r["seconds"][k] for r in rows if r["rep"]==i) for k in ["base","lut"]} for i in range(5)]
print(json.dumps(dict(cpu=cpu,arch=platform.machine(),compiler=sp.check_output(["g++","--version"],text=True).splitlines()[0],
    rows=rows,totals=totals,median_ratio=median(x["base"]/x["lut"] for x in totals)),indent=2))

