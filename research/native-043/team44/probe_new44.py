"""Run from noema33 with python3 -B team44.../probe_new44.py. No training or writes."""
from collections import Counter, defaultdict
from pathlib import Path
import json
import random
import sys
import time

sys.path.insert(0, str(Path.cwd()))
import probe43 as p


class Partial(p.Gate):
    """Silent misses on long contexts, while short canaries still work."""
    def get(self, key):
        if self.down and len(key) >= 8:
            return None
        return self._bank.get(key)


def run(window, seed=44003, repeats=199):
    start = time.perf_counter()
    rows = defaultdict(list)
    root = Path(__file__).resolve().parent/'private'
    for family in ('grid','stack','events'):
        for cycle in range(4):
            path = root/f'{family}-{cycle}'/'transfer.csv'
            for f, i, y, a, b, s, t in p.o.read(path):
                rows[f].append((i, y, b if t > s else a))
    assert len(rows) == 12 and all(len(x) == 160 for x in rows.values())
    counts = Counter()
    shuffled = [0] * repeats
    for f in sorted(rows):
        data = Path(f).read_bytes()
        rng = random.Random(f'{seed}:{Path(f).name}')
        nblocks = len(rows[f]) // 32
        mask = [j < nblocks // 2 for j in range(nblocks)]
        rng.shuffle(mask)
        controls = [rng.sample(mask, nblocks) for _ in shuffled]
        counts['blocks'] += nblocks
        counts['down_blocks'] += sum(mask)
        bank = defaultdict(Counter)
        gate, partial = p.Gate(bank), Partial(bank)
        pos = 0
        for j, (i, target, base) in enumerate(rows[f][:32*nblocks]):
            assert 64 <= i and pos <= i and data[i] == target
            history = data[:i]
            while pos < i:
                p.o.add(bank, history, pos)
                pos += 1
            block = j // 32
            down = mask[block]
            if j % 32 == 0:
                lo = max(0, i - window)
                local = p.replay(history[lo:])
                seen = i
            while seen < i:
                p.o.add(local, history[lo:], seen - lo)
                seen += 1
            repair = p.o.memory(local, history[lo:], i-lo, base)
            gate.down = False
            healthy = p.read_primary(gate, history, base)
            partial.down = gate.down = down
            hard = p.read_primary(gate, history, base)
            soft = p.read_primary(partial, history, base)
            alarm = not gate.available(data[:3])
            short = not partial.available(data[:3])
            dual = short or not partial.available(data[:13])
            assert alarm == dual == down and not short
            assert hard == (base if down else healthy)
            counts['n'] += 1
            counts['fault_positions'] += down
            counts['dual_false_positives'] += dual and not down
            counts['short_missed_partial'] += down and not short
            counts['partial_changed_prediction'] += soft != healthy
            for mode, pred in {
                'healthy': healthy, 'hard': hard, 'hard_repaired': repair if alarm else hard,
                'false_alarm_healthy': repair if down else healthy,
                'partial_short': repair if short else soft,
                'partial_dual': repair if dual else soft, 'local_only': repair,
                'native_margin': base
            }.items():
                counts[mode] += pred == target
            for k, flags in enumerate(controls):
                shuffled[k] += (repair if flags[block] else hard) == target
    return dict(seed=seed, files=len(rows), dataset='private', window=window,
                prefix_only=True, full_blocks_only=True, counts=dict(counts),
                permutations=repeats, shuffled_hard_mean=sum(shuffled)/repeats,
                shuffled_hard_ge=sum(v >= counts['hard_repaired'] for v in shuffled),
                seconds=round(time.perf_counter()-start, 5))


if __name__ == '__main__':
    print(json.dumps([run(1024), run(128)], sort_keys=True))
