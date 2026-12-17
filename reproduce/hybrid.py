"""Cycle 9. Frozen hybrid rule, paired replay against both cycle 8 policies."""
import itertools
import json
import platform
import random
import subprocess
import tempfile
import time
from pathlib import Path
from hashlib import sha256

from reproduce.stagnation import COMPILER, FLAGS, trial

MODES = {0: "fixed", 8: "adaptive", -2: "hybrid"}


def source9():
    return (trial().replace("vector<int> changes;", """
        vector<int> changes;
        int history[97] = {initial};
        vector<array<int,3>> checks;
        """).replace("if (patience > 0", """
        if (patience == -2) {
            int step = gen + 1;
            history[step] = best;
            if (step >= 16 && step % 4 == 0 && best < 512) {
                set<array<unsigned char,24>> elite;
                for (int i=0; i<16; ++i) {
                    auto code = p[i].a;
                    for (int j=0; j<24; ++j) code[j] %= (j%3 == 0 ? 6 : 8);
                    elite.insert(code);
                }
                int gain = best - history[step-16];
                int limit = 8 + 8*(gain >= 8) + 8*(512-best <= 96) + 4*(elite.size() >= 8);
                checks.push_back({best, gain, int(elite.size())});
                if (step-last >= limit) break;
            }
        }
        if (patience > 0""").replace("cout << endl;", """
        if (patience == -2) {
            cout << " |";
            for (auto q : checks) cout << ' ' << q[0] << ',' << q[1] << ',' << q[2];
        }
        cout << endl;"""))


def schedule9():
    rng = random.Random(809)
    for b in range(6):
        permutations = list(itertools.permutations(MODES))
        rng.shuffle(permutations)
        for i, order in enumerate(permutations):
            for mode in order:
                yield 6*b+i, mode


def main():
    compiler = subprocess.check_output(["g++","--version"], text=True).splitlines()[0]
    if compiler != COMPILER:
        raise ValueError(compiler)
    with tempfile.TemporaryDirectory() as tmp:
        src, exe = Path(tmp,"trial.cpp"), Path(tmp,"trial")
        src.write_text(source9())
        subprocess.run(["g++", *FLAGS, src, "-o", exe], check=True, timeout=60)
        print(json.dumps(dict(host=platform.platform(), compiler=compiler, flags=FLAGS,
                              sha=sha256(src.read_bytes()).hexdigest())), flush=True)
        for block, mode in schedule9():
            start = 6001 + block*32
            cmd = ["taskset","-c","0",exe,str(mode),*map(str,range(start,start+32))]
            t = time.perf_counter()
            raw = subprocess.check_output(cmd, text=True, timeout=20)
            elapsed = time.perf_counter()-t
            if len(raw.splitlines()) != 32:
                raise ValueError("incomplete block")
            path = Path(f"{MODES[mode]}-{block//12}.txt")
            with path.open("w" if block%12 == 0 else "a") as log:
                log.write(raw)
            print(block,mode,elapsed,sha256(raw.encode()).hexdigest(),flush=True)


if __name__ == "__main__":
    main()
