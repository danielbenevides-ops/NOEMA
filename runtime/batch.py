"""Persistent Linux workers for the pinned Genesis loop and a separate byte oracle."""
import hashlib
import os
import select
import subprocess
from pathlib import Path
from time import monotonic_ns

from runtime.genesis_worker import DIGEST, ROOT

# The original population, scoring, PRNG, mutation and sorting code stay intact.
# Only the outer seed loop, stopping protocol and output change.
START = r"""
int main() {
    int seed;
    cout << "ready" << endl;
    cin.peek();
    confine();
    while (cin >> seed) {
"""
LOOP = r"""
    auto send = [&]() {
        cout << count << ' ' << p[0].score;
        for (auto a : p[0].a) cout << ' ' << int(a);
        cout << endl;
    };
    send();
    int batch;
    long long deadline;
    while (cin >> batch >> deadline) {
        if (batch == 0) break;
        if (batch < 0 || batch > 128) _exit(92);
        for (int j = 0; j < batch && p[0].score < 512 && count < 224000; ++j) {
            timespec now;
            if (clock_gettime(CLOCK_MONOTONIC, &now)) _exit(93);
            if (now.tv_sec * 1000000000LL + now.tv_nsec >= deadline) break;
"""
END = """
        }
        send();
    }
    }
    _exit(0);
}
"""


TARGETS = {
    "poly": ("x*y+x+y", "(x+1)*(y+1)-1"),
    "square": ("(x+y)*(x+y)", "x*x+2*x*y+y*y"),
    "xor": ("(x*y)^(x+y)", "(x+y)^(y*x)"),
}


HELD_OUT = {
    "difference": ("(x-y)*(x-y)", "x*x+y*y-2*x*y"),
    "product": ("x*y-x", "x*(y-1)"),
    "mixed": ("(x^y)+x", "x+(y^x)"),
}


NOVEL = {
    "quadratic": ("x*x+y", "y+x*x"),
    "carry": ("(x+y)^x", "x^(y+x)"),
    "factor": ("x*y+y", "(x+1)*y"),
}


STRESS = {
    "shift": ("x*y+x-y", "(x-1)*y+x"),
    "blend": ("(x+y)*(x^y)", "(y^x)*(y+x)"),
    "norm": ("x*x+y*y", "(x+y)*(x+y)-2*x*y"),
}


TRANSFER = {
    "sumprod": ("x*(x+y)", "x*x+x*y"),
    "xorprod": ("x*(x^y)", "(y^x)*x"),
    "double": ("x*y+2*x", "x*(y+2)"),
}


PERCEPTION = {
    "minus": ("x*y-2*x", "x*(y-2)"),
    "bitadd": ("(x^y)+y", "y+(y^x)"),
    "curve": ("x*x-y", "x*x+256-y"),
}


RESERVED = {
    "less": ("x*y-y", "(x-1)*y"),
    "toggle": ("(x+y)^y", "y^(y+x)"),
    "cross": ("x*x+x*y+y", "x*(x+y)+y"),
}


def build_pool(directory, target="poly", *, telemetry=False):
    raw = (ROOT / "genesis/genesis.cpp").read_bytes()
    if hashlib.sha256(raw).hexdigest() != DIGEST:
        raise ValueError("review changed Genesis source before instrumentation")
    source = raw.decode()
    prefix, body = source.split("int main(){for(int seed=1;seed<=5;seed++){")
    init, mutations = body.split("for(int gen=0;gen<2000&&p[0].score<512;gen++){")
    program = prefix + START + init + LOOP + mutations.split("}int correct=0;")[0] + END
    objective, check = {**TARGETS, **HELD_OUT, **NOVEL, **STRESS, **TRANSFER, **PERCEPTION, **RESERVED}[target]
    program = program.replace("x*y+x+y", objective)
    if telemetry:
        extra = (ROOT / "runtime/metrics.inc").read_text()
        program = program.replace("cout << endl;", extra + "cout << endl;")
    oracle = (ROOT / "runtime/oracle.cpp").read_text().replace("(x+1)*(y+1)-1", check)
    paths = []
    for name, code in (("search", program), ("verify", oracle)):
        path = Path(directory) / name
        subprocess.run(["g++", "-std=c++17", "-O3", "-include", str(ROOT / "runtime/limits.h"),
                        "-x", "c++", "-", "-o", str(path)], input=code.encode(),
                       check=True, timeout=45)
        paths.append(path)
    return paths


class Process:
    def __init__(self, path):
        self.proc = subprocess.Popen([path], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                     stderr=subprocess.DEVNULL, env={}, close_fds=True)
        try:
            if self.read(monotonic_ns() + 1_000_000_000) != b"ready\n":
                raise RuntimeError("invalid handshake")
        except BaseException:
            self.close()
            raise

    def read(self, deadline):
        remaining = (deadline - monotonic_ns()) / 1e9
        if remaining <= 0 or not select.select([self.proc.stdout], [], [], remaining)[0]:
            raise TimeoutError("worker response timeout")
        line = os.read(self.proc.stdout.fileno(), 256)
        if not line.endswith(b"\n"):
            raise RuntimeError(f"bad response, status {self.proc.poll()}")
        return line

    def request(self, command, deadline):
        self.proc.stdin.write((command + "\n").encode())
        self.proc.stdin.flush()
        return self.read(deadline)

    def verify(self, genome):
        if len(genome) != 24:
            raise ValueError("expected 24 bytes")
        result = self.request(" ".join(map(str, genome)), monotonic_ns() + 100_000_000)
        if result not in (b"0\n", b"1\n"):
            raise ValueError("invalid verification")
        return int(result)

    def close(self):
        self.proc.kill()
        self.proc.wait()
        self.proc.stdin.close()
        self.proc.stdout.close()


class Search(Process):
    count = None

    def reset(self, seed, deadline):
        command = ("" if self.count is None else "0 0\n") + str(seed)
        self.count = self.score = 0
        self.receive(command, 0, deadline)

    def advance(self, size, deadline):
        if type(size) is not int or not 1 <= size <= 128:
            raise ValueError("invalid batch")
        self.receive(f"{size} {deadline}", size, deadline)

    def receive(self, command, size, deadline):
        # Allow a final in-flight generation to report its work, never credit late hits.
        line = self.request(command, deadline + 100_000_000)
        count, score, *genes = map(int, line.split())
        if not (self.count <= count <= self.count + size * 112 and count % 112 == 0
                and self.score <= score <= 512 and len(genes) == 24):
            raise ValueError("invalid worker state")
        self.count, self.score, self.genome = count, score, bytes(genes)
