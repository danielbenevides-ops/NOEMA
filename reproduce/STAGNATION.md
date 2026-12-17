# Cycle 8 — stagnation versus 48 generations

2026-12-17 · [Prespecified design](https://github.com/danielbenevides-ops/NOEMA/issues/8#issuecomment-7817346701)

**Keep fixed 48 as the reference.** Stagnation contains useful predictive
information, but the tested rule stopped many seeds prematurely. Its lower
point estimate for cost per hit is uncertain. No shared defaults changed.

## Test on 1024 fresh paired seeds

| Policy | Verified hits | Calls | Calls per hit | EPYC hits/s | Oracle N1 hits/s |
|---|---:|---:|---:|---:|---:|
| Fixed 48 | 353 (34.47%) | 4727328 | 13391.86 | 41.97 | 47.84 |
| 8 generations without improvement | 114 (11.13%) | 1310992 | 11499.93 | 46.71 | 48.31 |

Median adaptive stop was generation 8, mean 10.29 and maximum 36. The
fixed mean was 40.08. Adaptive stopped earlier 910 times, tied 114 times
and never ran longer. Both solved 114, fixed alone 239, adaptive alone 0,
neither 671. Example seed 4517 stalled through generation 8, first improved
at 13 and solved at 28. The intended rescue mechanism never reached 48.

- Primary fitness-call saving per verified hit was 14.13% (95% paired
  bootstrap interval −0.20% to 25.02%). Calls include 128 initial scores
  and 112 per generation. These are attempts with equal seed counts and
  unequal costs, not a fixed-budget race. A hit means a successful attempt
  on the same byte polynomial, not a distinct function or an improvement count.
- Wall throughput ratios were 1.113× EPYC (0.973–1.255) and 1.010× Oracle
  (0.876–1.147). All intervals include no improvement.
- With extra overhead k in equivalent fitness calls per attempt, compare
  (1310992 + 1024k)/114 against (4727328 + 1024k)/353.
  The point-estimate advantage disappears at k ≈ 311.09. This sensitivity
  calculation excludes overhead already in the measured counts.

## Does the signal distinguish populations?

Exploratory fixed-arm audit of seeds still running after eight generations:
191/402 (47.51%) with an earlier strict improvement solved by 48, versus
127/587 (21.64%) without one. These are associations. Many stalled seeds
still recover. Prefix estimates for unconditional caps 10 and 11 bracket
the adaptive total cost (1260592 and 1369344 calls) but gave only 53 and
58 hits, respectively. This supports further study of selective continuation.
Next test a minimum initial runway plus patience on unseen seeds. Keep
the training examples fixed across restarts in a separate control.

## Protocol and audit

Use [cycle 3](PINNED.md) Linux setup on CPU 0, GCC 14.2.0-19,
-O3 -march=native. The temporary variant builds on [cycle 7](RESTART.md)
and logs strict increases in best training score. Start last at 0, set last
to the current generation when score increases, then stop if generation
minus last reaches patience. Ties count as stagnation. A score of 512
terminates either policy for exhaustive verification. The adaptive cap is
96. A new attempt uses a new seed, redrawing genomes and training examples.

The 512 calibration seeds 4001–4512 ran to first training hit or 96. Replay
each patience on their logged improvements. A change exactly on the deadline
resets it, a change later cannot be reached. Because the guard consumes no
random numbers, each shorter trajectory is a prefix. Calibration selected
8 before processing seeds 4513–5536 on either host. Direct reruns of both
policies used 32 paired blocks of 32, 16 first in each order, shuffled
with seed 808. Same seeds on both hosts, no doubling of sample size.
Rate = hits / total block wall seconds, including process launch, search,
logging, held-out and C++ verification, excluding compilation and offline
audit. Percentile intervals use 10000 paired bootstrap draws (808),
resampling test seeds for costs and whole blocks for rates. Conditional on
the selected patience, one task and one timing session per machine.

## Replay

In a disposable checkout on each host with Python 3.10+ and taskset, run
the capture once in the repository root. It writes calibration.txt,
fixed.txt and adaptive.txt in the working directory. Use fresh directories.
Analysis uses NumPy and committed copies under reproduce/stall/ plus
x86.log and arm.log. Compare hashes before retaining one shared trace set.

```sh
python3 -m reproduce.stagnation > host.log
python3 -m reproduce.check_stagnation
python3 -m unittest discover -s reproduce
/opt/noema/lean/bin/lean reproduce/Replay.lean
```

Columns are seed, initial/final scores, held-out matches, exhaustive matches
(0 placeholder unless training-perfect), mutation count, hex genome and
strict improvement generations. Host logs record metadata then block,
patience (0 for fixed), seconds and output SHA-256. All hashes matched.
Independent NumPy replay verified the terminal results of all 2560 records.
15 tests passed. Lean 4.12 compiled 10 theorems including patienceBoundary
(propext, Classical.choice, Quot.sound). This proves the arithmetic
deadline convention only.

## Analyzer output

```text
calibration patience, calls, hits, cost
4 365584 28 13056.57
8 654208 70 9345.83
12 922560 94 9814.47
16 1185424 121 9796.89
24 1657504 166 9984.96
32 2057792 186 11063.4
40 2429744 204 11910.51
locked 8
calls, hits, calls/hit 4727328 353 13391.86402266289
calls, hits, calls/hit 1310992 114 11499.929824561403
both, lost, rescued, neither 114 239 0 671
shorter/equal/longer 910 114 0
savings % 14.127489607867794 CI [-0.20061501 25.02224093]
x86_64 total s, worst block s, hits/s
8.410165821000191 0.2916185479998603 41.97301307883356
2.4404188050011726 0.08430270500002734 46.713293540591785
rate ratio 1.1129363873128444 CI [0.97261512 1.25545148]
aarch64 total s, worst block s, hits/s
7.379178229997706 0.2664133690013841 47.83730504908942
2.359909819002496 0.09229543000037665 48.3069306640651
rate ratio 1.0098171419667927 CI [0.87569307 1.14692989]
improved by 8 False later hits/at risk 127 587
improved by 8 True later hits/at risk 191 402
fixed prefix 10 calls, hits 1260592 53
fixed prefix 11 calls, hits 1369344 58
```
