"""Direct cycle 10 comparison. Run in a fresh checkout with Linux taskset."""
import json
import platform
import random
import subprocess
import tempfile
import time
from hashlib import sha256
from pathlib import Path

from reproduce.hybrid import COMPILER, FLAGS, source9

TASKS = ("poly", "sum", "product", "linear", "squares", "mixed")
ARMS = ("full", "simple")


def generate10(arm):
    cpp = source9().replace("int target(int x,int y){return (x*y+x+y)&255;}", """
int task;
int target(int x,int y) {
    switch (task) {
        case 0: return (x*y+x+y)&255;
        case 1: return (x+y)&255;
        case 2: return (x*y)&255;
        case 3: return (3*x+y)&255;
        case 4: return (x*x+y*y)&255;
        case 5: return ((x+y)^x)&255;
        default: abort();
    }
}""").replace("for(int iarg=2;", "task=stoi(argv[2]);for(int iarg=3;")
    if arm == "simple":
        left = cpp.index("set<array<unsigned char,24>> elite;")
        right = cpp.index("int gain =", left)
        cpp = (cpp[:left] + cpp[right:]).replace(" + 4*(elite.size() >= 8)", "")
        cpp = cpp.replace("int(elite.size())", "0")
        if "elite" in cpp:
            raise ValueError("diversity code still present")
    elif arm != "full":
        raise ValueError(arm)
    return cpp


def schedule10():
    rng = random.Random(810)
    order = {t: rng.sample([0,1]*12,24) for t in TASKS}
    for block in range(24):
        for task in rng.sample(TASKS,len(TASKS)):
            for arm in (ARMS[::-1] if order[task][block] else ARMS):
                yield block,task,arm


def main():
    version = subprocess.check_output(["g++","--version"],text=True).splitlines()[0]
    if version != COMPILER:
        raise ValueError(version)
    with tempfile.TemporaryDirectory() as tmp:
        hashes = {}
        for arm in ARMS:
            src = Path(tmp,arm+".cpp")
            src.write_text(generate10(arm))
            hashes[arm] = sha256(src.read_bytes()).hexdigest()
            subprocess.run(["g++",*FLAGS,src,"-o",Path(tmp,arm)],check=True,timeout=60)
        print(json.dumps(dict(host=platform.platform(),compiler=version,flags=FLAGS,
                              hashes=hashes)),flush=True)
        for block,task,arm in schedule10():
            first = 8001 + 16*block
            cmd = ["taskset","-c","0",Path(tmp,arm),"-2",str(TASKS.index(task)),
                   *map(str,range(first,first+16))]
            t = time.perf_counter()
            raw = subprocess.check_output(cmd,text=True,timeout=15)
            wall = time.perf_counter()-t
            if len(raw.splitlines()) != 16:
                raise ValueError("incomplete batch")
            with Path(f"{task}-{arm}.txt").open("a" if block else "w") as out:
                out.write(raw)
            print(block,task,arm,wall,sha256(raw.encode()).hexdigest(),flush=True)


if __name__ == "__main__":
    main()
