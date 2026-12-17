# Cycle 4 — CPU contention, 2026-12-17, issue #8

Hypothesis: one runnable competitor on the same logical CPU adds waiting
time while leaving Genesis CPU consumption and scores approximately stable.
Plan recorded in [issue #8](https://github.com/danielbenevides-ops/NOEMA/issues/8#issuecomment-7816765754).

## Observations

All 128 pairs took longer with the competitor. Every measured replay had
the historical per-seed counts and scores, 58912 mutation evaluations and
256/256 held-out per seed. These are repeated measurements of five fixed
seeds, not independent discoveries or accepted improvements.

| Host | Build | Internal median ms, control → shared | Worst ms, control → shared | Paired internal change | Process wall change | Process CPU change |
|---|---|---:|---:|---:|---:|---:|
| EPYC 9V74 | -O3 | 107.914 → 203.892 | 123.547 → 245.527 | +88.68% | +95.28% | −2.27% |
| EPYC 9V74 | native | 99.237 → 195.075 | 125.572 → 229.821 | +94.74% | +98.51% | −0.86% |
| Neoverse-N1 | -O3 | 85.147 → 167.733 | 106.407 → 192.585 | +96.41% | +95.39% | +0.07% |
| Neoverse-N1 | native | 80.707 → 156.818 | 98.895 → 171.748 | +93.73% | +96.88% | +0.10% |

For each metric, report median of 100 × (shared/control − 1) over 32
adjacent pairs, computed before rounding. The ratio of column medians can
differ. Internal elapsed sums the existing timers including held-out checks.
Process wall includes launch, initialization and output capture. Process CPU
is the child user + system time delta before reaping the competitor, excluding
its CPU consumption. The wall vs CPU gap is consistent with scheduler waiting.
It is not a direct measurement of run queue delay.

## Protocol and limits

Debian GCC 14.2.0-19 on both native hosts, same source as [cycle 3](PINNED.md)
and same temporary ARM compiler procedure. Native means -O3 -march=native.
One warmup per build per host excluded. Four blocks separated by two seconds,
eight pairs per build per block, four in each order, shuffled with seed 804.
All 256 measured runs retained vs 28 in cycle 3. One CPU selected after a
one-second idle tick sample. The Python worker inherits affinity, signals
readiness, runs a busy loop with a three-second alarm, then is stopped
after the paired treatment run. Control means no added worker.

On Oracle all four CPUs showed zero idle ticks during selection, so CPU 0
won the tie. On x86 CPU 3 was selected. Observed one-minute load ranges were
4.63–4.90 and 0.11–0.59 respectively. Load includes this experiment, is
smoothed and host-dependent. This intervention estimates the cost of a
same-CPU competitor, not a coefficient per unit of ambient load or an
architecture effect. Blocks are consecutive, not independent days. No
significance or equivalence test is claimed. A useful next control is the
same worker pinned to another core to distinguish shared resources from
direct scheduling contention.

## Replay

From the repository root, use Linux and Python 3.10+ with the toolchain
above. Run only on a host authorized for a single bounded competitor.
Each capture takes 128 measured replays. Preserve both original archives.

```sh
python3 -m reproduce.contention > replay.jsonl
python3 -m reproduce.analyze_load
python3 -m unittest reproduce.test_genesis reproduce.test_compare reproduce.test_load
```

The analysis and seven passing tests read committed load-arm.jsonl and
load-x86.jsonl beside the scripts. To analyze fresh captures substitute
both files in a disposable copy. Tests cover pair balance, seed scores,
truncation, duplication, reordering and negative CPU time. No Lean theorem
about scheduler behavior is asserted.

## Analyzer output

```text
x86_64
load1 range 0.1103515625 0.59326171875
baseline internal median ms, worst ms, paired %, slower pairs, block %: 107.914 203.892 123.547 245.527 88.681 32 [86.42, 92.71, 87.76, 86.39]
baseline wall median ms, worst ms, paired %, slower pairs, block %: 112.925 220.681 131.876 284.069 95.278 32 [92.7, 95.35, 97.2, 92.41]
baseline cpu median ms, worst ms, paired %, slower pairs, block %: 111.223 108.84 127.468 125.291 -2.272 8 [-3.12, -2.04, -1.57, -3.52]
native internal median ms, worst ms, paired %, slower pairs, block %: 99.237 195.075 125.572 229.821 94.737 32 [96.73, 99.2, 88.08, 93.96]
native wall median ms, worst ms, paired %, slower pairs, block %: 104.482 205.724 135.616 249.566 98.51 32 [99.1, 98.51, 96.6, 99.12]
native cpu median ms, worst ms, paired %, slower pairs, block %: 102.349 101.206 117.997 117.709 -0.855 13 [-1.04, -0.22, -1.7, -0.37]
aarch64
load1 range 4.6318359375 4.90087890625
baseline internal median ms, worst ms, paired %, slower pairs, block %: 85.147 167.733 106.407 192.585 96.41 32 [98.27, 96.15, 97.49, 95.66]
baseline wall median ms, worst ms, paired %, slower pairs, block %: 92.132 178.604 111.069 208.146 95.386 32 [96.34, 96.98, 93.17, 95.39]
baseline cpu median ms, worst ms, paired %, slower pairs, block %: 87.928 88.013 88.529 88.505 0.07 21 [0.06, 0.1, 0.07, 0.09]
native internal median ms, worst ms, paired %, slower pairs, block %: 80.707 156.818 98.895 171.748 93.725 32 [92.49, 94.95, 93.7, 93.69]
native wall median ms, worst ms, paired %, slower pairs, block %: 87.221 170.124 105.897 180.816 96.883 32 [95.37, 99.58, 96.36, 95.89]
native cpu median ms, worst ms, paired %, slower pairs, block %: 83.518 83.554 83.974 84.041 0.104 21 [0.05, 0.08, 0.18, 0.1]
```
