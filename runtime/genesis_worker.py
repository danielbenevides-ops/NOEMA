"""Build an instrumented temporary copy. Never change the source checkout."""
import hashlib
import os
import select
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIGEST = "575bc1d53e1d54c4d9f024e65185cfdacd0ba27bd0c135606934f55455277a50"


def build(directory):
    raw = (ROOT / "genesis/genesis.cpp").read_bytes()
    if hashlib.sha256(raw).hexdigest() != DIGEST:
        raise ValueError("Genesis source changed: re-review instrumentation")
    source = raw.decode()
    # Initialize stdio buffers before locking down the process. The parent
    # sends the seed first and one token for each requested generation.
    start = '''int main(){
        int seed;
        if (!(cin >> seed)) return 1;
        cout << "ready" << endl;
        confine();
        {'''
    source = source.replace("int main(){for(int seed=1;seed<=5;seed++){", start)
    report = '''auto report=[&](){
        cout << count << " " << p[0].score;
        for(auto a:p[0].a) cout << " " << int(a);
        cout << endl;
    }; report();'''
    source = source.replace("int count=0;", "int count=0;" + report)
    source = source.replace("gen++){", "gen++){int token; if(!(cin>>token)) _exit(0);")
    source = source.split("}int correct=0;")[0] + "report();} _exit(0);}}"
    exe = Path(directory) / "worker"
    subprocess.run(["g++", "-std=c++17", "-O3", "-include", str(ROOT / "runtime/limits.h"),
                    "-x", "c++", "-", "-o", str(exe)], input=source.encode(),
                   check=True, timeout=45)
    return exe


class Worker:
    def __init__(self, exe, seed):
        self.proc = subprocess.Popen([exe], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                     stderr=subprocess.DEVNULL, bufsize=0, env={},
                                     close_fds=True)
        self.buffer = b""
        try:
            self.proc.stdin.write(f"{seed}\n".encode())
            if self.line() != b"ready":
                raise RuntimeError("unexpected worker protocol")
            self.update(0, 0)
        except BaseException:
            self.close()
            raise

    def line(self):
        while b"\n" not in self.buffer:
            if not select.select([self.proc.stdout], [], [], 3)[0]:
                raise TimeoutError("worker stalled")
            data = os.read(self.proc.stdout.fileno(), 512)
            if not data or len(self.buffer) > 256:
                raise RuntimeError(f"bad worker output, status {self.proc.poll()}")
            self.buffer += data
        line, self.buffer = self.buffer.split(b"\n", 1)
        return line

    def update(self, expected, previous):
        count, score, *genes = map(int, self.line().split())
        if count != expected or not previous <= score <= 512 or len(genes) != 24:
            raise ValueError("invalid Genesis observation")
        self.count, self.score, self.genome = count, score, bytes(genes)

    def advance(self):
        previous = self.score
        self.proc.stdin.write(b"1\n")
        self.update(self.count + 112, previous)
        return int(self.score > previous), self.score == 512

    def close(self):
        self.proc.kill()
        self.proc.wait()
        self.proc.stdin.close()
        self.proc.stdout.close()
