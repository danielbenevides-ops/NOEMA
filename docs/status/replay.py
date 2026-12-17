"""Replay the archived C++ baselines from the repository root (Linux, GCC)."""
import hashlib
import json
import platform
import random
import statistics
import subprocess
import tempfile
from pathlib import Path


def output(*args):
    return subprocess.check_output(args, text=True, timeout=60).strip()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def measure(name, raw):
    if name == "genesis":
        rows = [line.split() for line in raw.splitlines()]
        require([int(r[0]) for r in rows] == list(range(1, 6)), "seeds")
        for r in rows:
            require(r[1::2] == ["initial", "final", "heldout", "candidates", "seconds"], r)
            require(r[4] == "512" and r[6] == "256/256", r)
            require(int(r[8]) % 112 == 0 and float(r[10]) > 0, r)
        count = sum(int(r[8]) for r in rows)
        require(count == 58912, "historical count mismatch")
        return sum(float(r[10]) for r in rows), count
    n, passed, checksum, seconds, rate = raw.split()
    require(n == passed == "20000000" and float(seconds) > 0, raw)
    require(abs(float(rate) * float(seconds) / int(n) / 60 - 1) < 2e-5, raw)
    return float(seconds), int(n)


def replay(tmp):
    sources = {"genesis": Path("genesis/genesis.cpp"), "micro": Path("evolution/micro.cpp")}
    cpu = next(line.split(":", 1)[1].strip() for line in
               Path("/proc/cpuinfo").read_text().splitlines() if line.startswith("model name"))
    print(json.dumps(dict(cpu=cpu, arch=platform.machine(), python=platform.python_version(),
                          compiler=output("g++", "--version").splitlines()[0], flags="-O3",
                          order_seed=7, blobs={k: output("git", "hash-object", p)
                                               for k, p in sources.items()})))
    src = sources["micro"].read_text()
    require(src.count("if(old==newv)") == 1, "unexpected micro source")
    sources["control"] = tmp / "control.cpp"
    sources["control"].write_text(src.replace("if(old==newv)", "if(true)"))
    assembly = {}
    for name, path in sources.items():
        subprocess.run(["g++", "-O3", path, "-o", tmp / name], check=True, timeout=60)
        if name != "genesis":
            lines = output("g++", "-O3", "-S", path, "-o", "-").splitlines()
            normalized = "\n".join(s for s in lines if not s.lstrip().startswith(".file"))
            assembly[name] = hashlib.sha256(normalized.encode()).hexdigest()
    print(json.dumps(dict(assembly_sha256=assembly, identical=assembly["micro"] == assembly["control"])))
    times = {k: [] for k in sources}
    rng = random.Random(7)
    checksums = set()
    for trial in range(1, 12):
        order = list(sources)
        rng.shuffle(order)
        for name in order:
            raw = output(tmp / name)
            print(json.dumps(dict(trial=trial, name=name, raw=raw)), flush=True)
            seconds, count = measure(name, raw)
            times[name].append(seconds)
            if name != "genesis":
                checksums.add(raw.split()[2])
                require(len(checksums) == 1, "checksum mismatch")
    for name, values in times.items():
        median = statistics.median(values)
        count = 58912 if name == "genesis" else 20000000
        print(json.dumps(dict(name=name, min_s=min(values), median_s=median,
                              max_s=max(values), per_min_at_median=60 * count / median)))


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as directory:
        replay(Path(directory))
