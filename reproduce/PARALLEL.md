# Cycle 5 — two Genesis processes, 2026-12-17

[Plan](https://github.com/danielbenevides-ops/NOEMA/issues/8#issuecomment-7816886737).
Hypothesis: placing two replays on distinct logical CPUs improves batch
throughput relative to serial execution. Unlike cycle 4, both workers
perform measured Genesis work. Each batch runs exactly two copies of the
same binary on seeds 1–5. All 432 measured outputs matched the reference
scores and mutation counts (58912 per copy, 117824 per batch). These
are repeated evaluations. No new genomes or improved solutions are claimed.

## Results

| Host and placement | Batch wall median / worst ms | Combined CPU median ms | Median paired speedup | Faster than serial |
|---|---:|---:|---:|---:|
| EPYC 9V74 serial | 205.777 / 241.968 | 204.801 | 1 | — |
| EPYC shared CPU | 201.074 / 230.868 | 200.715 | 1.027 | 32/36 |
| EPYC separate CPUs | 105.729 / 131.521 | 204.646 | 1.958 | 36/36 |
| Oracle Neoverse-N1 serial | 192.316 / 321.260 | 168.582 | 1 | — |
| Oracle shared CPU | 180.318 / 257.461 | 168.013 | 1.054 | 27/36 |
| Oracle separate CPUs | 131.511 / 166.210 | 168.314 | 1.478 | 36/36 |

Speedup is median(serial batch wall / concurrent batch wall) within
matched triplets. CPU sums user and system time for both children.
Separate CPUs consistently reduced completion time with similar total CPU
cost. A small shared-CPU advantage may include overlapping launch or wait
overhead. It does not establish concurrent computation on one CPU.
The Oracle VM had higher observed load. Hosts differ in other ways too,
so the smaller gain cannot be attributed solely to background load or ISA.
For two independent replays, prefer distinct CPUs when available. Next
measure scaling of *distinct* seeds under a fixed total evaluation budget.

## Protocol and reproduction

Linux with taskset and CPUs 0 and 1 available. Both hosts exposed separate
core IDs on socket 0, with no guarantee of physical host isolation.
Debian GCC 14.2.0-19, -O3 -march=native, same Genesis hash and temporary
ARM setup as [cycle 3](PINNED.md). One excluded split warmup per host.
Six blocks with one-second gaps, each containing all six permutations of
the three placements shuffled with seed 805. Primary CPU alternates by
triplet. Serial waits for process one before starting process two. Shared
starts both on the primary CPU. Split starts the second on the other CPU.
Wall timing includes launch through collection of both outputs. No barrier
synchronizes entry to the C++ loop. All measured batches retained.

```sh
python3 -m reproduce.parallel > replay.jsonl
python3 -m reproduce.analyze_parallel
python3 -m unittest discover -s reproduce
/opt/noema/lean/bin/lean reproduce/Replay.lean
```

Run capture separately on each host. Analysis and nine passing tests use
parallel-arm.jsonl and parallel-x86.jsonl beside the scripts. Replace those
in a disposable copy to analyze fresh data. Tests reject missing workers,
bad placement, invalid timings and wrong scores or counts.

## Ideal limit

For fixed costs a and b in natural-number ticks, ideal serial cost is
a + b and ideal concurrent cost is max(a,b). The smaller cost cannot exceed
the larger, so a + b ≤ 2 max(a,b), with equality exactly for a = b.
For positive total cost the ideal ratio is at most two. Actual runs have
different costs and scheduling delays. Two x86 block medians above two
therefore do not prove superlinear scaling. Lean 4.12 first rejected
unqualified max lemmas. Using Nat.max_eq_left and Nat.max_eq_right,
Replay.twoWorkerBound compiled with propext, Classical.choice and Quot.sound.
This certifies the arithmetic model only.

## Analyzer output

```text
x86_64
serial wall median/max ms 205.777 241.968 CPU ms 204.801 speedup 1.0 wins 0 blocks [1.0, 1.0, 1.0, 1.0, 1.0, 1.0]
shared wall median/max ms 201.074 230.868 CPU ms 200.715 speedup 1.0266 wins 32 blocks [1.023, 1.024, 1.025, 1.054, 1.036, 1.027]
split wall median/max ms 105.729 131.521 CPU ms 204.646 speedup 1.9577 wins 36 blocks [1.929, 1.932, 2.025, 2.069, 1.925, 1.883]
load range 0.0810546875 0.43310546875
aarch64
serial wall median/max ms 192.316 321.26 CPU ms 168.582 speedup 1.0 wins 0 blocks [1.0, 1.0, 1.0, 1.0, 1.0, 1.0]
shared wall median/max ms 180.318 257.461 CPU ms 168.013 speedup 1.0538 wins 27 blocks [1.077, 1.074, 0.974, 1.101, 1.176, 1.033]
split wall median/max ms 131.511 166.21 CPU ms 168.314 speedup 1.478 wins 36 blocks [1.579, 1.464, 1.397, 1.567, 1.564, 1.455]
load range 3.7177734375 4.5380859375
```
