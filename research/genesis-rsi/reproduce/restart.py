"""Collect first-hit traces and time direct capped reruns in shuffled blocks."""
import hashlib
import json
import platform
import random
import subprocess
import tempfile
import time
from pathlib import Path

from reproduce.distinct import COMPILER, FLAGS, generate

CAPS = (8,16,24,32,48,64,80,96,128,160,192,256,384,512,1024,2000)


def source():
    return (generate().replace("iarg=1;", "iarg=2;")
            .replace("for(int gen=0;gen<96;", "int cap=stoi(argv[1]);for(int gen=0;gen<cap&&p[0].score<512;")
            .replace("for (int x=0;", "if (p[0].score==512) for (int x=0;"))


def decode(line):
    seed, start, end, held, full, count, code = line.split()
    n = int(count)
    if (n % 112 or not 0 <= n <= 224000 or not 0 <= int(start) <= int(end) <= 512
            or (n == 0) != (int(start) == 512) or len(bytes.fromhex(code)) != 24):
        raise ValueError(line)
    return int(seed), n//112, int(end)==512, int(full)==65536


def totals(rows, cap):
    calls = sum(128 + 112*min(g, cap) for _, g, _, _ in rows)
    hits = sum(g <= cap and perfect and valid for _, g, perfect, valid in rows)
    return calls, hits


def choose(rows):
    def cost(cap):
        calls, hits = totals(rows, cap)
        return calls/hits if hits else float("inf")
    return min(CAPS, key=cost)


def execute(exe, cap, ids):
    start = time.perf_counter()
    raw = subprocess.check_output(["taskset", "-c", "0", exe, str(cap), *map(str, ids)],
                                  text=True, timeout=90)
    elapsed = time.perf_counter()-start
    rows = list(map(decode, raw.splitlines()))
    if [r[0] for r in rows] != list(ids) or any(g > cap or (not p and g != cap)
                                               for _, g, p, _ in rows):
        raise ValueError("seed or cap violation")
    return raw, rows, elapsed


def main():
    version = subprocess.check_output(["g++","--version"], text=True).splitlines()[0]
    if version != COMPILER:
        raise ValueError(version)
    with tempfile.TemporaryDirectory() as tmp:
        src, exe = Path(tmp,"trial.cpp"), Path(tmp,"trial")
        src.write_text(source())
        subprocess.run(["g++", *FLAGS, src, "-o", exe], check=True, timeout=60)
        raw, train, _ = execute(exe, 2000, range(2001,2513))
        best = choose(train)
        print("locked", best, flush=True)
        test_raw, test, _ = execute(exe, 2000, range(2513,3025))
        trace = raw + test_raw
        Path("trace.txt").write_text(trace)
        print(json.dumps(dict(host=platform.platform(), compiler=version, selected=best,
                              source=hashlib.sha256(src.read_bytes()).hexdigest(),
                              trace=hashlib.sha256(trace.encode()).hexdigest())), flush=True)
        rng = random.Random(807)
        for i in range(0,512,32):
            caps = sorted({best, 96, 2000})
            rng.shuffle(caps)
            for cap in caps:
                output, rows, elapsed = execute(exe, cap, range(2513+i,2545+i))
                if totals(rows, cap) != totals(test[i:i+32], cap):
                    raise ValueError("direct run disagrees with projected totals")
                for line, original in zip(output.splitlines(), test_raw.splitlines()[i:i+32], strict=True):
                    if decode(original)[1] <= cap and line != original:
                        raise ValueError("different winner")
                print(json.dumps(dict(offset=i, cap=cap, seconds=elapsed,
                                      digest=hashlib.sha256(output.encode()).hexdigest())), flush=True)


if __name__ == "__main__":
    main()
