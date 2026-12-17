# Cycle 10 — is elite diversity worth computing?

2026-12-17 · [Prespecified comparison](https://github.com/danielbenevides-ops/NOEMA/issues/8#issuecomment-7817669287)

**Retain the full hybrid as the reference.** Removing diversity reduced
pooled fitness calls per verified hit by 1.94% (95% paired bootstrap
interval 1.24 to 2.62%). Neither host showed a clear wall throughput gain.
The simplified rule stopped earlier on 196 of 2304 task-seed pairs,
lost 18 successes and rescued none. The pooled cost advantage depends
on the task mix. No changes to shared Genesis code or defaults.

## Direct comparison

Values in each cell are full / simplified. All arithmetic is modulo 256.
A hit is an attempt whose final program matches all 65536 input pairs.
The two machines replay the same seeds. Their hit counts are not added.

| Target | Hits out of 384 | Calls/hit | EPYC hits/s | Oracle N1 hits/s |
|---|---:|---:|---:|---:|
| xy+x+y | 115 / 111 | 7508 / 7634 | 65.04 / 63.15 | 64.17 / 62.06 |
| x+y | 384 / 384 | 188 / 188 | 596.92 / 568.99 | 436.71 / 451.37 |
| xy | 383 / 383 | 207 / 207 | 550.74 / 573.95 | 441.55 / 441.00 |
| 3x+y | 6 / 6 | 130851 / 130701 | 3.84 / 3.82 | 4.05 / 4.10 |
| x²+y² | 34 / 34 | 30786 / 30141 | 16.93 / 16.80 | 18.13 / 17.71 |
| (x+y) XOR x | 207 / 193 | 4063 / 3889 | 112.44 / 114.65 | 116.18 / 118.38 |
| Pooled | 1129 / 1111 | 3266 / 3203 | 132.52 / 132.59 | 130.10 / 130.38 |

Pooled calls were 3687728 / 3558480. Rates divide total hits by total
wall time. Simplified/full throughput ratios were 1.0005 on EPYC
(95% interval 0.9858–1.0148) and 1.0022 on Oracle (0.9801–1.0234).
The mixed target illustrates the tradeoff: fewer hits, but 4.27% lower
cost per hit. The polynomial lost four hits and cost 1.68% more per hit.
Only six linear hits per arm make its rate particularly uncertain.

### Exploratory sensitivity

Sum and product contributed 767 hits to each arm with identical call
counts. Removing both leaves 362 / 344 hits. Simplified then cost 1.39%
more per hit (saving interval −3.73 to +0.58%) and delivered about 3%
fewer hits/s on both hosts. These exclusions were chosen after seeing the
results. No per-task significance claim or extrapolation to arbitrary
functions. Next use a new task set with prespecified difficulty strata
and fixed total compute, reporting both success probability and throughput.

## Design and reproducibility

Use the [cycle 3 toolchain](PINNED.md) and [cycle 9 rule](HYBRID.md).
Both compiled variants use an identical task selector, CPU 0, GCC
14.2.0-19 -O3 -march=native. The simplified source removes the elite
decoding, set construction and four-generation bonus. It emits a zero
placeholder for diversity. Base patience is 8, with +8 each for recent
gain ≥8 and score ≥416. Both arms check every four generations from 16,
stop immediately at training score 512 and have a hard cap of 96.
This comparison measures the combined effect of removing computation and
changing stopping times. It does not identify the cost of the set alone.

Fresh seeds 8001–8384 are reused across six tasks. 24 consecutive blocks
of 16 seeds, shuffled task order and 12 blocks per arm-first order per
task (809+1 = 810). Each timed block includes launch, search, checks,
C++ validation and output collection. No compilation or offline audit.
All blocks retained. See output for worst times. Pooled worst blocks
sum all six task times at a shared block index. Costs include 128 initial
evaluations plus 112 per generation. The pooled metric is a ratio of
sums with equal attempt counts, not an average of task ratios.
95% percentile intervals use 10000 paired bootstrap draws with seed 808,
resampling the same seed IDs across all tasks for costs and matching block
indices across tasks for rates. One session per host, uncontrolled background load.

Run capture only in a fresh disposable checkout with Linux taskset, Python
3.10+ and NumPy for analysis. The capture writes task-arm files to the
current directory. Repeat on each native host, verify the SHA-256 block
digests and keep one copy of the matching raw data. Analysis reads committed
reproduce/multi_data/ files and x86.log and arm.log in that directory.

```sh
python3 -m reproduce.multitask > host.log
python3 -m reproduce.check_multi
python3 -m unittest discover -s reproduce
/opt/noema/lean/bin/lean reproduce/Replay.lean
```

Each task-arm file has 384 [cycle 9 format](HYBRID.md) records. Host logs
contain metadata then block, task, arm, seconds and output SHA-256.
All 288 block digests matched across hosts. The independent NumPy audit
checked all 4608 records across the full byte domain. It checks improvement
events and score/gain checkpoints over each common prefix and identical
terminal records when stop times agree. Intermediate genomes are not archived.
21 tests passed, including corrupted records and metadata checks.

Lean 4.12 compiled 14 arithmetic theorems. Replay.diversityBonus is
definitional (no axioms). Replay.simpleStopsNoLater uses propext and
Quot.sound to show that when the full rule stops at a common checkpoint,
the simplified threshold is also met. On a common deterministic path
this implies no later stop. Lean does not verify the C++ implementation.

## Analyzer output

For pooled rows the earlier-stop count is the number of seed IDs affected
on at least one task. The last line counts task-seed pairs separately.

```text
poly calls / hits / cost (full, simple), earlier stops 863392 115 7507.76 847376 111 7634.02 27
saving % -1.682
x86_64 full/simple hits/s, ratio, worst block s 65.037 63.15434 0.97105 0.08944 0.08922
aarch64 full/simple hits/s, ratio, worst block s 64.16765 62.06176 0.96718 0.11656 0.11369
sum calls / hits / cost (full, simple), earlier stops 72336 384 188.38 72336 384 188.38 0
saving % 0.0
x86_64 full/simple hits/s, ratio, worst block s 596.91888 568.99057 0.95321 0.02943 0.0499
aarch64 full/simple hits/s, ratio, worst block s 436.70863 451.3655 1.03356 0.04814 0.04976
product calls / hits / cost (full, simple), earlier stops 79168 383 206.7 79168 383 206.7 0
saving % 0.0
x86_64 full/simple hits/s, ratio, worst block s 550.7426 573.94799 1.04213 0.05613 0.03186
aarch64 full/simple hits/s, ratio, worst block s 441.54848 441.00095 0.99876 0.04978 0.05727
linear calls / hits / cost (full, simple), earlier stops 785104 6 130850.67 784208 6 130701.33 2
saving % 0.114
x86_64 full/simple hits/s, ratio, worst block s 3.83654 3.81508 0.99441 0.08142 0.07333
aarch64 full/simple hits/s, ratio, worst block s 4.04959 4.10108 1.01272 0.09481 0.08935
squares calls / hits / cost (full, simple), earlier stops 1046736 34 30786.35 1024784 34 30140.71 28
saving % 2.097
x86_64 full/simple hits/s, ratio, worst block s 16.93459 16.80274 0.99221 0.10314 0.1045
aarch64 full/simple hits/s, ratio, worst block s 18.12697 17.7092 0.97695 0.10783 0.11447
mixed calls / hits / cost (full, simple), earlier stops 840992 207 4062.76 750608 193 3889.16 139
saving % 4.273
x86_64 full/simple hits/s, ratio, worst block s 112.43725 114.65122 1.01969 0.09838 0.09155
aarch64 full/simple hits/s, ratio, worst block s 116.17692 118.38498 1.01901 0.10195 0.09582
pooled calls / hits / cost (full, simple), earlier stops 3687728 1129 3266.37 3558480 1111 3202.95 173
saving % 1.941
95% CI [1.23827747 2.6225517 ]
x86_64 full/simple hits/s, ratio, worst block s 132.51776 132.58805 1.00053 0.40472 0.38303
95% CI [0.98584879 1.01484528]
aarch64 full/simple hits/s, ratio, worst block s 130.09999 130.38406 1.00218 0.48342 0.45474
95% CI [0.98008496 1.02339701]
Exploratory: excluding sum and product
pooled calls / hits / cost (full, simple), earlier stops 3536224 362 9768.57 3406976 344 9904.0 173
saving % -1.386
95% CI [-3.73450979  0.58171039]
x86_64 full/simple hits/s, ratio, worst block s 50.41161 48.88342 0.96969 0.34807 0.3263
95% CI [0.94690856 0.99137686]
aarch64 full/simple hits/s, ratio, worst block s 52.22735 50.57522 0.96837 0.38656 0.37398
95% CI [0.93711637 0.99821414]
poly lost seeds [8114, 8312, 8315, 8378]
sum lost seeds []
product lost seeds []
linear lost seeds []
squares lost seeds []
mixed lost seeds [8021, 8053, 8059, 8127, 8203, 8232, 8249, 8254, 8277, 8279, 8281, 8287, 8294, 8338]
earlier task-seed pairs 196
```
