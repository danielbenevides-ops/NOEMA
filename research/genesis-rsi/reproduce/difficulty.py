"""Pilot-budget policy plus isolated diagnostics for the linear task."""
import json
import platform
import random
import subprocess
import sys
import tempfile
import time
from hashlib import sha256
from pathlib import Path

from reproduce.multitask import COMPILER, FLAGS, TASKS, generate10

ARMS = ("fixed", "hybrid", "pilot")
DIAG = {"bits": (3,192), "absolute": (8,192), "double": (6,48), "swap": (7,48)}


def budget(hits):
    if not 0 <= hits <= 32:
        raise ValueError("pilot hits")
    return 16 if hits >= 24 else 32 if hits >= 8 else 48 if hits >= 2 else 96


def source11():
    cpp = generate10("full").replace("default: abort();", """
        case 6: return (2*x+y)&255;
        case 7: return (x+3*y)&255;
        case 8: return (3*x+y)&255;
        default: abort();""")
    old = "8-__builtin_popcount(unsigned(run(g,x,y)^target(x,y)))"
    if cpp.count(old)!=1:
        raise ValueError("unknown scorer")
    cpp = cpp.replace(old, f"(task==8 ? 255-abs(run(g,x,y)-target(x,y)) : {old})")
    cpp = cpp.replace("int patience = stoi(argv[1]), cap = patience == 0 ? 48 : 96;",
                      "int cap = stoi(argv[1]), patience = cap == -2 ? -2 : -1; if(cap==-2) cap=96;")
    return cpp.replace("512", "(task==8 ? 16320 : 512)")


def schedule():
    rng = random.Random(811)
    for block in range(8):
        for task in rng.sample(TASKS,len(TASKS)):
            for arm in rng.sample(ARMS,3):
                yield block,task,arm


def main(diagnose):
    compiler = subprocess.check_output(["g++","--version"],text=True).splitlines()[0]
    if compiler!=COMPILER:
        raise ValueError(compiler)
    with tempfile.TemporaryDirectory() as tmp:
        src,exe = Path(tmp,"task.cpp"),Path(tmp,"task")
        src.write_text(source11())
        subprocess.run(["g++",*FLAGS,src,"-o",exe],check=True,timeout=60)
        print(json.dumps(dict(host=platform.platform(),compiler=compiler,flags=FLAGS,
                              sha=sha256(src.read_bytes()).hexdigest())),flush=True)

        def capture(name, block, task, cap, first):
            cmd = ["taskset","-c","0",exe,str(cap),str(task),*map(str,range(first,first+32))]
            t = time.perf_counter()
            raw = subprocess.check_output(cmd,text=True,timeout=40)
            elapsed = time.perf_counter()-t
            if len(raw.splitlines())!=32:
                raise ValueError("incomplete block")
            with Path(name+".txt").open("a" if block else "w") as out:
                out.write(raw)
            print(name,block,cap,elapsed,sha256(raw.encode()).hexdigest(),flush=True)
            return raw

        if diagnose:
            for block in range(12):
                for name,(task,cap) in DIAG.items():
                    capture(name,block,task,cap,8001+32*block)
            return
        limits = {}
        for block,task,arm in schedule():
            cap = -2 if arm=="hybrid" else limits[task] if arm=="pilot" and block else 48
            raw = capture(task+"-"+arm,block,TASKS.index(task),cap,9001+32*block)
            if arm=="pilot" and block==0:
                hits = sum(line.split()[2]=="512" for line in raw.splitlines())
                limits[task] = budget(hits)


if __name__=="__main__":
    main("--diagnose" in sys.argv)
