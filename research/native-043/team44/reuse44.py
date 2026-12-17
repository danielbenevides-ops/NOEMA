"""Three snapshots of the same file families, paired search budgets and full replay cost.
Run from team folder under /var/tmp/noema33. No model loading or model updates.
"""
import hashlib
import json
from pathlib import Path
import statistics
import sys
import time

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import reuse43 as search
import synth42 as synth
import meta41 as meta

LAB = ROOT / 'lab41'
STAGES = [LAB, LAB / 'round.0OjYZ7/lab41', LAB / 'round.mqgAhn/lab41']
SEEDS = range(44001, 44009)


def replay(folder, seed, prior, allowed, validation):
    cpu, wall = time.process_time_ns(), time.monotonic_ns()
    rows = list(meta.read(folder / 'fit.csv'))
    train = [r for r in rows if r[0] in allowed]
    dev = [r for r in rows if r[0] == validation]
    tr, val = synth.cases(train), synth.cases(dev)
    train_names, dev_names = ({row[0] for row in items} for items in (train, dev))
    if not tr or not val or train_names & dev_names:
        raise ValueError('Invalid training split')
    tree, curve, _ = search.run(seed, prior, tr, val)
    # The returned tree is fixed before access to transfer rows.
    rows = list(meta.read(folder / 'transfer.csv'))
    if not rows or any(r[0] in train_names | dev_names for r in rows):
        raise ValueError('Invalid transfer split')
    hits = sum(synth.choose(tree, a, b, s, t) == y for _, _, y, a, b, s, t in rows)
    target = synth.score(search.BASE, val) + 2
    first = next((i*search.BATCH for i, score in enumerate(curve, 1) if score >= target), None)
    return tree, dict(n=len(rows), hits=hits, first=first,
                      cpu_ms=round((time.process_time_ns()-cpu)/1e6, 3),
                      wall_ms=round((time.monotonic_ns()-wall)/1e6, 3))


def main():
    search.ROUNDS = 4
    cap = search.BATCH * search.ROUNDS
    files = [folder / f for folder in STAGES for f in ('fit.csv', 'transfer.csv')]
    def hashes():
        return [hashlib.sha256(p.read_bytes()).hexdigest() for p in files]
    fingerprints = hashes()
    # Validate group membership across ALL stages, including future snapshots.
    sets = [{row[0] for row in meta.read(path)} for path in files]
    if set.union(*sets[::2]) & set.union(*sets[1::2]):
        raise ValueError('Cross-stage overlap')
    # Three static training files, one fresh validation file per stage.
    # Never train on a dev file. No dev file is used twice for selection.
    if any(x != sets[0] for x in sets[::2]) or len(sets[0]) != 6:
        raise ValueError('Expected six stable file names')
    ordered = sorted(sets[0])
    allowed, validation = set(ordered[::2]), ordered[1::2]
    consumed = set()
    for name in validation:
        if name in consumed or name in allowed:
            raise ValueError('Dev exposed to prior')
        consumed.update(allowed | {name})
    results = []
    prior = {}
    for idx, folder in enumerate(STAGES):
        cycle = []
        for seed in SEEDS:
            pair = {}
            for arm in (['reuse', 'cold'] if (seed + idx) % 2 else ['cold', 'reuse']):
                tree, pair[arm] = replay(folder, seed + 100*idx, prior.get(seed) if arm == 'reuse' else None,
                                         allowed, validation[idx])
                if arm == 'reuse':
                    prior[seed] = tree
            cycle.append(pair)
        results.append(cycle)
    if hashes() != fingerprints:
        raise RuntimeError('Input changed')
    def summary(pairs):
        out = {}
        for arm in ('cold', 'reuse'):
            runs = [p[arm] for p in pairs]
            out[arm] = dict(hits=sum(r['hits'] for r in runs), n=sum(r['n'] for r in runs),
                            cpu_ms=round(sum(r['cpu_ms'] for r in runs), 3),
                            wall_ms=round(sum(r['wall_ms'] for r in runs), 3),
                            reaches=sum(r['first'] is not None for r in runs),
                            mean_capped=statistics.mean(r['first'] or cap for r in runs))
        return out
    print(json.dumps(dict(split='train sorted indices 0,2,4 / dev 1 then 3 then 5',
                          seed_start=SEEDS.start, paired_seeds=len(SEEDS), budget_per_stage=cap,
                          inputs_sha256=fingerprints, stages=list(map(summary, results)),
                          total=summary(sum(results, [])), records=results), indent=2))


if __name__ == '__main__':
    main()
