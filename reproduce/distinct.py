"""Fixed-budget trials generated from the exact archived Genesis source."""
import hashlib
import json
import platform
import random
import subprocess
import tempfile
import time
from pathlib import Path

from reproduce.compare import SHA
from reproduce.genesis import SOURCE

COMPILER = "g++ (Debian 14.2.0-19) 14.2.0"
FLAGS = ["-O3", "-march=native"]


def generate():
    if hashlib.sha256(SOURCE.read_bytes()).hexdigest() != SHA:
        raise ValueError("unreviewed Genesis revision")
    code = SOURCE.read_text().replace(
        "int main(){for(int seed=1;seed<=5;seed++){",
        "int main(int argc,char** argv){for(int iarg=1;iarg<argc;iarg++){int seed=stoi(argv[iarg]);")
    code = code.replace("gen<2000&&p[0].score<512", "gen<96")
    return code.split("cout<<seed", 1)[0] + """
    int full = 0;
    for (int x=0; x<256; ++x)
        for (int y=0; y<256; ++y)
            full += run(p[0],x,y)==target(x,y);
    cout << seed << ' ' << initial << ' ' << p[0].score << ' '
         << correct << ' ' << full << ' ' << count << ' ' << hex;
    for (auto b : p[0].a) cout << setfill('0') << setw(2) << unsigned(b);
    cout << dec << endl;
}}
"""


def schedule():
    rng = random.Random(806)
    for block in range(4):
        order = [1, 2] * 3
        rng.shuffle(order)
        for j, first in enumerate(order):
            index = block*6 + j
            for workers in (first, 3-first):
                yield index, workers


def batch(exe, seeds, workers, primary):
    children = []
    start = time.perf_counter()
    try:
        for k in range(workers):
            cmd = ["taskset", "-c", str(primary ^ k), exe, *map(str, seeds[k::workers])]
            children.append(subprocess.Popen(cmd, stdout=subprocess.PIPE, text=True))
        outputs = [p.communicate(timeout=10)[0] for p in children]
        wall = time.perf_counter() - start
        if any(p.returncode for p in children):
            raise RuntimeError("Genesis worker failed")
    finally:
        for p in children:
            if p.poll() is None:
                p.kill()
                p.communicate()
    return wall, outputs


def main():
    compiler = subprocess.check_output(["g++", "--version"], text=True).splitlines()[0]
    if compiler != COMPILER:
        raise ValueError(compiler)
    with tempfile.TemporaryDirectory() as tmp:
        src, exe = Path(tmp, "trial.cpp"), Path(tmp, "trial")
        src.write_text(generate())
        subprocess.run(["g++", *FLAGS, src, "-o", exe], check=True, timeout=60)
        print(json.dumps(dict(host=platform.platform(), compiler=compiler, flags=FLAGS,
                              sha=SHA, trial=hashlib.sha256(src.read_bytes()).hexdigest())))
        batch(exe, [999, 1000], 2, 0)
        for index, workers in schedule():
            first = 1001 + 8*index
            wall, raw = batch(exe, list(range(first, first+8)), workers, index % 2)
            print(json.dumps(dict(index=index, workers=workers, wall=wall, raw=raw)), flush=True)


if __name__ == "__main__":
    main()
