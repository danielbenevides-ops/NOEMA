# Cycle 7 — when to restart Genesis, 2026-12-17

[Plan](https://github.com/danielbenevides-ops/NOEMA/issues/8#issuecomment-7817182109).
For inexpensive independent attempts at the archived byte polynomial,
use **48 generations** as a provisional cutoff. Verify a perfect training
result immediately, otherwise start a fresh seed when the cap is reached.
This is a reproduction result only. No production or Genesis defaults changed.

## Decision

The calibration winner was 48 (193/512). On the disjoint test seeds:

| Cap | Exhaustive successes / 512 | Fitness calls per success | EPYC hits/s | Oracle N1 hits/s |
|---:|---:|---:|---:|---:|
| 32 | 141 | 11787 | unmeasured | unmeasured |
| 48 | 192 | 11870 | 47.58 | 50.62 |
| 64 | 234 | 12044 | unmeasured | unmeasured |
| 96 | 287 | 12893 | 44.09 | 49.87 |
| 2000 | 477 | 38370 | 15.94 | 17.81 |

48 saved 69.07% of fitness calls per hit vs 2000 (paired 95% bootstrap
interval 62.98–73.72%). Observed rate ratios 2.985× and 2.842× apply to
this task and stopping policy. Savings vs 96 were 7.93% (−0.25 to 14.83%).
The 32 cap had a 0.70% lower observed test cost than 48, an exploratory
comparison. No unique optimum established. With only one seed allowed,
2000 had the highest observed success fraction (93.16% vs 37.50% for 48).

Let C be total fitness calls and H verified hits. Independent restarts
with identical attempt distribution have expected cost E[C_attempt]/p
until success by conditioning on first-attempt failure (p > 0). C/H
estimates this quantity. Extending a cap helps when extra cost per extra
hit is below C/H. From 48 to 96, 1421168 extra calls bought 95 hits
(14960 each) versus 11870 per hit at 48. This is a population-average
decision, not a predictor of progress for an individual seed.
Extra external restart overhead can change it. The measured policy already
counts initialization, and timing includes verification and data generation.
Each restart also redraws training examples, so this does not isolate the
effect of resetting genomes on a fixed dataset.

## Design and checks

Seeds 2001–2512 select the minimum cost/hit among 16 caps, ties shorter.
The runner locks selection before seeds 2513–3024. No test results feed
selection. The archived Genesis loop was restored in a generated temporary
copy with a configurable cap, stopping on the first 512/512 training score.
It scores 128 initial genomes then 112 mutations per generation. A cap c
costs 128 + 112 min(g,c) for observed stop g. Because the cap only changes
the loop guard, the RNG and population state up to the earlier stop agree
by induction. The full trace therefore supplies all prefix costs and hits.
No claims about what would occur after 2000 generations.

Training-perfect candidates must pass all 65536 byte pairs. No such candidate
failed here. The independent NumPy evaluator checked all 1024 terminal genomes.
For nonperfect training results the C++ full field is a skipped-check zero.
Trace columns are seed, initial score, final score, held-out hits, full hits,
mutation count, hex genome. Full traces and all direct block output digests
matched across hosts. Hits are successful attempts, not distinct functions,
improvements, or unique genomes. Failed attempts remain in cost and time totals.

Both native hosts used [cycle 3 compiler setup](PINNED.md), CPU 0, GCC
14.2.0-19 -O3 -march=native. Actual timed reruns of 48, 96 and 2000 used
16 paired blocks of 32 test seeds with shuffled order (807). Elapsed time
includes taskset/process launch, training, held-out, C++ exhaustive checks
on training successes and output capture. Excludes compilation, offline
NumPy verification and the initial curve collection. 96 is an early-stop
comparator here, unlike the fixed-length cycle 6. Intervals use 10000 paired
percentile resamples of seeds for fitness calls (807), blocks for rates
(808), conditional on the locked cap. Timing intervals are exploratory
and cannot capture all host drift. Both hosts replay identical seeds.
Next compare 32, 48 and 64 on fresh tasks with fixed training sets.

## Reproduce

From repository root in a disposable checkout with Linux taskset, Python
3.10+ and NumPy for analysis. The runner writes trace.txt in its working
directory. Capture once on each host. Compare trace hashes before retaining
one copy as reproduce/restart-trace.txt. The committed timing files are
reproduce/restart-x86.log and reproduce/restart-arm.log.

```sh
python3 -m reproduce.restart > host.log
python3 -m reproduce.check_restart
python3 -m unittest discover -s reproduce
/opt/noema/lean/bin/lean reproduce/Replay.lean
```

13 tests passed. Lean 4.12 compiled nine theorems. Replay.extensionCriterion
uses propext, Classical.choice and Quot.sound to prove the cross-multiplied
comparison. Replay.cappedScoreCalls uses propext. The probabilistic model
and implementation are outside those arithmetic proofs.

## Full analyzer output

```text
selected 48 training-perfect failures 0
cap | train hits cost/hit | test hits cost/hit | test evaluations
8 22 23607.27 20 26012.8 520256
16 69 13565.22 74 12669.84 937568
24 108 12182.22 106 12401.51 1314560
32 137 12163.15 141 11787.12 1661984
48 193 11832.04 192 11869.75 2278992
64 225 12562.49 234 12043.9 2818272
80 258 12851.84 270 12160.77 3283408
96 283 13248.9 287 12892.54 3700160
128 323 13893.6 321 13857.35 4448208
160 355 14371.06 340 15012.66 5104304
192 374 15063.44 355 16035.61 5692640
256 408 15951.8 381 17633.13 6718224
384 434 17922.88 413 20160.31 8326208
512 450 19526.36 427 22499.71 9607376
1024 480 23388.43 456 29801.86 13589648
2000 495 27882.15 477 38370.01 18302496
paired cost savings CI vs 96 [-0.25139482 14.83136339]
paired cost savings CI vs 2000 [62.97945163 73.7158053 ]
x86_64 48 seconds, max block, seconds/hit, hits/s 4.03569 0.27083 0.02102 47.57556
x86_64 96 seconds, max block, seconds/hit, hits/s 6.509 0.46758 0.02268 44.09278
x86_64 2000 seconds, max block, seconds/hit, hits/s 29.92629 2.9277 0.06274 15.93916
x86_64 rate ratio vs 96 1.079 [1.00179825 1.16197269]
x86_64 rate ratio vs 2000 2.9848 [2.5368904 3.5028838]
aarch64 48 seconds, max block, seconds/hit, hits/s 3.79267 0.30771 0.01975 50.62395
aarch64 96 seconds, max block, seconds/hit, hits/s 5.75515 0.42024 0.02005 49.86838
aarch64 2000 seconds, max block, seconds/hit, hits/s 26.78035 2.57473 0.05614 17.81157
aarch64 rate ratio vs 96 1.0152 [0.92577219 1.10502579]
aarch64 rate ratio vs 2000 2.8422 [2.4358241  3.32325766]
```
