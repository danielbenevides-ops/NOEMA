# Cycle 9 — hybrid restart, 2026-12-17

[Protocol locked before collection](https://github.com/danielbenevides-ops/NOEMA/issues/8#issuecomment-7817479956).
For repeated attempts on this Genesis task the hybrid is a promising
alternative to fixed 48. Its fitness-call advantage over patience 8 remains
uncertain. Keep all three policies as benchmarks. No Genesis defaults changed.

## Results on 1152 fresh matched seeds

| Policy | Verified hits | Mean generations | Fitness calls | Calls/hit | EPYC hits/s | Oracle N1 hits/s |
|---|---:|---:|---:|---:|---:|---:|
| Fixed 48 | 443 (38.46%) | 38.86 | 5161920 | 11652.19 | 43.69 | 55.01 |
| Patience 8 | 154 (13.37%) | 10.22 | 1466592 | 9523.32 | 51.40 | 57.63 |
| Hybrid | 279 (24.22%) | 18.90 | 2585584 | 9267.33 | 54.55 | 62.97 |

- Relative to fixed 48 the hybrid saved 20.47% of fitness calls per hit
  (95% paired bootstrap interval 14.62% to 25.61%). It lost 165 successes
  and gained one. Seed 6975 scored 446 at generation 48 and solved at 68.
  Fixed 48 had the highest chance per attempt.
- Relative to patience 8 it recovered 125 hits and lost none. Estimated
  savings 2.69% (−6.88% to 12.44%). The EPYC throughput interval includes
  parity. The ARM interval narrowly excludes it. No broad superiority claim.
- A hit is a successful attempt verified on 65536 input pairs. Initial
  scoring costs 128 calls and each generation 112. These are repeated
  attempts with equal seed counts and different total budgets. Measuring
  calls per hit omits policy computation, captured in the wall timings.

## Frozen policy

Reuse the pinned [cycle 8](STAGNATION.md) source generator and guards.
All arms stop at the first 512 training score. Hybrid checks unsolved
populations every four generations starting at 16, with a hard cap of 96.
Restart when generations since the last strict improvement reach the sum of

- 8 base generations
- 8 if the best training score rose by at least 8 over the past 16 generations
- 8 if at most 96 of 512 training bits are still wrong
- 4 if the top 16 have at least 8 distinct decoded instruction sequences.

Decode each triple modulo (6,8,8). Diversity measures syntactic variation.
The score gap is a training proxy. Neither signal uses held-out outcomes.
The compiler, seed stream and underlying evaluator are unchanged. Each
new seed redraws training examples as well as genomes.

## Exploratory removal of individual bonuses

Removing a nonnegative bonus can only bring a stop forward at any common
checkpoint. Thus the logged prefix suffices to recover hit counts and
fitness-call costs. These are post hoc estimates without fresh wall timing.

| Removed | Earlier stops | Hits | Calls/hit |
|---|---:|---:|---:|
| Recent gain | 188 | 261 | 9499.65 |
| Score gap | 5 | 278 | 9292.60 |
| Diversity | 93 | 275 | 9203.37 |
| All three | 335 | 235 | 9880.10 |

Recent gain preserved the most hits individually. Removing diversity
slightly reduced observed cost per hit. Next test a simplified rule on
fresh seeds and measure the cost of decoding without reusing this test set.

## Protocol and reproduction

Both native hosts used the [cycle 3](PINNED.md) Debian GCC 14.2.0-19
setup, -O3 -march=native, CPU 0. Seeds 6001–7152 in 36 matched blocks of
32. Six sets of all six policy orders shuffled with seed 809. Rate is
hits divided by summed process wall time including launch, scoring,
policy checks, output and C++ validation. Compilation and offline NumPy
checks excluded. All measured blocks retained. The last section gives
worst block times. Percentile intervals resample matched seeds for cost
and matched blocks for throughput 10000 times (seed 808), conditional on
this task and session, without multiplicity correction. Both hosts replay
the same seeds. Background load and generalization to other tasks remain
uncontrolled.

From the repository root in a disposable checkout, Linux with taskset,
Python 3.10+ and NumPy for audit. The first command creates or replaces
fixed, adaptive and hybrid shards in the current directory. Use fresh
directories for capture. Analysis reads committed reproduce/hybrid_data/
files. For new data replace those copies and the two host logs together.

```sh
python3 -m reproduce.hybrid > host.log
python3 -m reproduce.check_hybrid
python3 -m reproduce.ablation
python3 -m unittest discover -s reproduce
/opt/noema/lean/bin/lean reproduce/Replay.lean
```

Three shards per arm contain 384 lines each, with [cycle 8](STAGNATION.md)
fields. Hybrid appends a pipe and score,gain,diversity triples in checkpoint
order. Logs contain metadata then block, mode (0 fixed, 8 adaptive, −2
hybrid), seconds and output SHA-256. All 108 block digests matched across
hosts. NumPy independently validated the 3456 final records and the audit
replayed stopping decisions from logged signals. Intermediate populations
were not retained to independently recompute diversity.

18 tests passed. Lean 4.12 compiled 12 arithmetic theorems including
Replay.hybridLimits and Replay.hybridDeadline (propext, Classical.choice,
Quot.sound). Patience lies in [8,28], so 28 stagnant generations suffice
at an eligible checkpoint. This does not bound total runtime to 28 generations.

## Analyzer output

```text
fixed mean/max generations, hits, calls, calls/hit 38.864583333333336 48 443 5161920 11652.189616252821
hybrid lost/rescued 165 1 cost savings % 20.467084126847634 CI [14.61787619 25.60563601]
adaptive mean/max generations, hits, calls, calls/hit 10.223958333333334 37 154 1466592 9523.324675324675
hybrid lost/rescued 0 125 cost savings % 2.688121209533323 CI [-6.88094285 12.44032246]
hybrid mean/max generations, hits, calls, calls/hit 18.89670138888889 68 279 2585584 9267.326164874552
aarch64 fixed seconds, max block, hits/s 8.052880500992615 0.24384436400032428 55.011371390075254
hybrid rate ratio 1.1446923130805406 CI [1.06723621 1.22035087]
aarch64 adaptive seconds, max block, hits/s 2.67233512400162 0.10135494399946765 57.62750285952034
hybrid rate ratio 1.092726403844771 CI [1.01031419 1.19015003]
aarch64 hybrid seconds, max block, hits/s 4.430604305005545 0.17190109100010886 62.971093962237916
x86_64 fixed seconds, max block, hits/s 10.139083575999393 0.3495613790000789 43.692311704446546
hybrid rate ratio 1.248547536126196 CI [1.18074159 1.31627361]
x86_64 adaptive seconds, max block, hits/s 2.9959413440010394 0.09634595199986506 51.402875529710826
hybrid rate ratio 1.0612621874570713 CI [0.9777251  1.15978492]
x86_64 hybrid seconds, max block, hits/s 5.114393012000164 0.1645907619999889 54.55192812624448
all earlier stops, hits, calls, calls per hit 0 279 2585584 9267.33
no_gain earlier stops, hits, calls, calls per hit 188 261 2479408 9499.65
no_gap earlier stops, hits, calls, calls per hit 5 278 2583344 9292.6
no_diversity earlier stops, hits, calls, calls per hit 93 275 2530928 9203.37
no_bonuses earlier stops, hits, calls, calls per hit 335 235 2321824 9880.1
```
