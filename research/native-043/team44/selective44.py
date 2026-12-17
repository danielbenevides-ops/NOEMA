"""From noema33: nice -n 18 python3 -B team44.../selective44.py.
Simulate per-key read misses only. Primary memory writes always succeed.
"""
import json
import random
import sys
from collections import Counter, defaultdict
from hashlib import blake2s
from pathlib import Path
from time import process_time_ns

sys.path.insert(0, str(Path.cwd()))
import probe43 as p

ROOT = Path(__file__).resolve().parent
SEED = 44617


class Selective(p.Gate):
    def __init__(self, bank, mode, salt):
        super().__init__(bank)
        self.mode = mode
        self.salt = salt

    def get(self, key):
        value = self._bank.get(key)
        if not value or self.mode == 'up':
            return value
        bucket = blake2s(key, key=self.salt, digest_size=1).digest()[0]
        if self.mode == 'down' and bucket < 128:
            return None
        if self.mode == 'evict' and sum(value.values()) == 1 and bucket < 64:
            return None
        return value


def alarm(gate, prefix):
    # The original two canaries, queried once at block start.
    return not gate.available(prefix[:3]) or not gate.available(prefix[:13])


def one_stream(path):
    rows = list(p.o.read(path))
    src = Path(rows[0][0]).read_bytes()
    assert len(rows) == 160 and len({r[0] for r in rows}) == 1
    name = path.parent.name
    rng = random.Random(f'{SEED}:{name}')
    modes = ['up', 'down', 'down', 'evict', 'evict']
    rng.shuffle(modes)
    bank = defaultdict(Counter)
    pos = 0
    blocks = []
    for j, mode in enumerate(modes):
        gate = Selective(bank, mode, f'{SEED}:{name}:{j}'.encode())
        block = Counter()
        for k, (_, i, y, a, b, s, t) in enumerate(rows[32*j:32*(j+1)]):
            assert 64 <= i and pos <= i and src[i] == y
            history = src[:i]
            base = b if t > s else a
            while pos < i:
                p.o.add(bank, history, pos)
                pos += 1
            if not k:
                begin = process_time_ns()
                detected = alarm(gate, history)
                block['probe_ns'] = process_time_ns() - begin
                lo = max(i-128, 0)
                seen = lo
                local = defaultdict(Counter)
            observed = p.read_primary(gate, history, base)
            normal = p.o.memory(bank, history, i, base)
            begin = process_time_ns()
            while seen < i:
                p.o.add(local, history[lo:], seen-lo)
                seen += 1
            repair = p.o.memory(local, history[lo:], i-lo, base)
            block['repair_ns'] += process_time_ns()-begin
            block['healthy_hits'] += normal == y
            block['changed'] += observed != normal
            block['unrepaired_hits'] += observed == y
            block['replay_hits'] += repair == y
            block['regulated_hits'] += (repair if detected else observed) == y
        block['positions'] += 32
        block['blocks'] += 1
        block['alarms'] += detected
        block['active_repair_ns'] += block['repair_ns'] if detected else 0
        block['affected_blocks'] += block['changed'] > 0
        blocks.append((mode, block))
    # Same alarm count per stream, assigned uniformly to blocks.
    nalarms = sum(b['alarms'] for _,b in blocks)
    expected = sum((nalarms*b['replay_hits'] + (5-nalarms)*b['unrepaired_hits'])/5
                   for _,b in blocks)
    return blocks, expected


def run():
    start = process_time_ns()
    files = sorted((ROOT/'private').glob('*-*/transfer.csv'))
    assert len(files) == 12
    by_mode = defaultdict(Counter)
    confusion = Counter(tp=0, tn=0, fp=0, fn=0)
    expected = 0
    total = Counter()
    for path in files:
        blocks, mean = one_stream(path)
        expected += mean
        for mode, block in blocks:
            by_mode[mode].update(block)
            total.update(block)
            if mode == 'down':
                confusion['tp' if block['alarms'] else 'fn'] += 1
            else:
                confusion['fp' if block['alarms'] else 'tn'] += 1
    return dict(seed=SEED, files=len(files), by_mode=by_mode, total=total,
                block_confusion=confusion, shuffled_expected_hits=round(expected, 3),
                all_arms_cpu_ns=process_time_ns()-start)


if __name__ == '__main__':
    print(json.dumps(run(), sort_keys=True))
