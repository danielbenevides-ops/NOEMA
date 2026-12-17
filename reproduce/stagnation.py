"""Cycle 8. Generate a temporary Genesis variant and lock patience before testing."""
import hashlib
import json
import platform
import random
import subprocess
import tempfile
import time
from pathlib import Path

from reproduce.restart import COMPILER, FLAGS, decode, source

GRID = (4, 8, 12, 16, 24, 32, 40)


def trial():
    return (source().replace("int cap=stoi(argv[1]);", """
        int patience = stoi(argv[1]), cap = patience == 0 ? 48 : 96;
        int best = initial, last = 0;
        vector<int> changes;
        """).replace("sort(p.begin(),p.end(),cmp);}int correct", """
        sort(p.begin(),p.end(),cmp);
        if (p[0].score > best) {
            best = p[0].score;
            last = gen + 1;
            changes.push_back(last);
        }
        if (patience > 0 && gen+1-last >= patience) break;
        }int correct""").replace("cout << dec << endl;", """
        cout << dec;
        for (int step : changes) cout << ' ' << step;
        cout << endl;"""))


def stop(changes, patience):
    if patience < 0:
        return 96
    if patience == 0:
        return 48
    last = 0
    for step in changes:
        if step > last + patience:
            break
        last = step
    return min(96, last + patience)


def read(line, patience):
    fields = line.split()
    seed, g, perfect, valid = decode(" ".join(fields[:7]))
    changes = list(map(int, fields[7:]))
    if changes != sorted(set(changes)) or any(not 1 <= j <= g for j in changes):
        raise ValueError("invalid improvement events")
    if g > stop(changes, patience) or (not perfect and g != stop(changes, patience)):
        raise ValueError("invalid stopping time")
    if perfect and g and (not changes or changes[-1] != g):
        raise ValueError("missing terminal improvement")
    return seed, g, valid, changes


def calibration(lines):
    rows = [read(line, -1) for line in lines]
    if [r[0] for r in rows] != list(range(4001,4513)):
        raise ValueError("calibration seed mismatch")
    scores = {}
    for p in GRID:
        calls = hits = 0
        for _, g, valid, changes in rows:
            end = min(g, stop(changes, p))
            calls += 128 + 112*end
            hits += int(valid and end == g)
        scores[p] = (calls, hits)
    return scores


def choose(scores):
    return min(GRID, key=lambda p: scores[p][0]/scores[p][1] if scores[p][1] else float("inf"))


def schedule(best):
    order = [0, best]*16
    random.Random(808).shuffle(order)
    for block, first in enumerate(order):
        for p in (first, best-first):
            yield block, p


def main():
    compiler = subprocess.check_output(["g++","--version"], text=True).splitlines()[0]
    if compiler != COMPILER:
        raise ValueError(compiler)
    with tempfile.TemporaryDirectory() as tmp:
        src, exe = Path(tmp, "adaptive.cpp"), Path(tmp, "adaptive")
        src.write_text(trial())
        subprocess.run(["g++", *FLAGS, src, "-o", exe], check=True, timeout=60)

        def run(p, start, n):
            cmd = ["taskset","-c","0",exe,str(p), *map(str,range(start,start+n))]
            t = time.perf_counter()
            raw = subprocess.check_output(cmd, text=True, timeout=60)
            return raw, time.perf_counter()-t

        train, _ = run(-1,4001,512)
        best = choose(calibration(train.splitlines()))
        Path("calibration.txt").write_text(train)
        print(json.dumps(dict(host=platform.platform(), compiler=compiler, patience=best,
                              sha=hashlib.sha256(src.read_bytes()).hexdigest(),
                              train=hashlib.sha256(train.encode()).hexdigest())), flush=True)
        records = {0: [], best: []}
        for block, p in schedule(best):
            raw, elapsed = run(p,4513+32*block,32)
            records[p].append(raw)
            print(block, p, elapsed, hashlib.sha256(raw.encode()).hexdigest(), flush=True)
        for p, chunks in records.items():
            Path("adaptive.txt" if p else "fixed.txt").write_text("".join(chunks))


if __name__ == "__main__":
    main()
