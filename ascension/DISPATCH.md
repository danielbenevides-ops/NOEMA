# Shape-dependent kernel selection on Oracle ARM64

A controller chooses one kernel per model at initialization. The selected
function pointer is reused across traces. This is a standalone experiment
on synthetic recurrent workloads with no production integration.

## Reproduction

In a disposable directory with dispatch.cpp on the Oracle aarch64 guest
(Ubuntu GCC 15.2.0, shared host, single process, no CPU pinning), run

```sh
g++ -std=c++17 -O3 -ffp-contract=off dispatch.cpp -o dispatch
./dispatch > dispatch.csv
```

This extends the column-major recurrence from arm_replay.cpp to variable
partitions. Each model has 96 units. Given block diagonal W and a state
partitioned into h_i, the i-th block of W h is W_i h_i by the zero
off-diagonal terms. Induction from h=0 preserves equality under identical
inputs and elementwise tanh. Models are constructed with zero cross-block
weights. Kernels preserve accumulation order within every block.

Synthetic weights use mt19937 seeds 901–903 with centered discrete draws
scaled by inverse square root of block width. Calibration uses 96 distinct
input steps generated from seed +100. Choose the lowest median of five
shuffled runs among dense (0), runtime-width blocks (1) and compile-time
blocks (2). Equal-width specializations exist for 96, 48, 32 and 24.
For 96 the specialization aliases dense. For 24+72 it aliases generic.
A separate input stream (seed +200, 512 steps) measures all kernels and
the cached plan (3) in seven shuffled rounds (order RNG seed +300).
All 49,152 outputs per replay compared numerically equal to dense in all
105 held-out rounds. The comparison costs are outside the replay timings.
Plan cost includes calibration output checks. CSV shape lists widths with
a trailing dash. Calibration time is repeated per model in ns.

## Results

Times in ms. Replay medians pool 21 observations per row. Setup is median
one-time plan cost across three models. Worst refers to maximum selected
time. Each timed replay includes state writes and tanh.

| Shape | Dense | Generic | Specialized | Selected | Worst | Setup |
|---|---:|---:|---:|---:|---:|---:|
| 96 | 1.790 | 1.780 | 1.793 | 1.772 | 1.793 | 5.438 |
| 48+48 | 1.791 | 1.077 | 0.689 | 0.689 | 0.718 | 3.746 |
| 32×3 | 1.792 | 0.845 | 0.833 | 0.833 | 0.857 | 3.653 |
| 24×4 | 1.787 | 0.737 | 0.739 | 0.737 | 0.752 | 3.465 |
| 24+72 | 1.789 | 1.265 | 1.274 | 1.263 | 1.284 | 4.444 |

All three 48+48 and 32×3 models selected specialization. All 24×4 and
96 models selected generic. The unequal shape used the generic kernel
through either alias. Small timing gaps between repeated calls to the
same function reflect measurement noise. For 48+48, the measured ratio
of dense to selected medians is 2.60. This advantage comes from the
specialized kernel. Its static use matches cached execution without setup.
At the medians, setup takes about four 512-step replays to amortize versus
dense and ten versus generic. Calibration is wasteful for a single replay
and for shapes with known optimal kernels. Next compare cached per-shape
plans against an offline lookup table on unseen workloads. No inference
speedup or quality claim for Qwen follows from these results.
