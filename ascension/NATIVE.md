# Native GGML control and batch selection

**Decision** Keep the selector experimental. Against a resident GGML graph
the median paired ratio was only 1.0127 on new workloads. The row-first
control was competitive without a persistent graph. The findings apply to
two projections on a single CPU thread in the [reference replay](LAYERS.md).

## Protocol

Use the same Oracle ARM64 guest and installed GGML libraries as the
[adaptive study](ADAPTIVE.md). Measure gate and up only. Independent
projection rows allow stacking the two weight matrices vertically, so a
single native ggml_mul_mat returns the gate rows followed by the up rows
for each token. The native operator chooses its internal implementation.
We did not verify a specific GEMM microkernel. This CPU path may differ
from an optimized deployed server using repacked weights or more threads.

0. Token first, no cache.
1. Row first with packed reuse gated by adjacent equal IDs.
2. Resident single-thread GGML graph, concatenated Q4_K weights and F32
   input. Include input copy, execution and output copy to identical layout.
3. Frozen selector including its decision time.

Calibration (native.csv) used echo and alternating color names at layers
4 and 24. After inspecting those timings, freeze the following rule:
one token uses mode 0. For 2 or 16 tokens use mode 2 only if the graph
is ready and no consecutive token IDs match. Otherwise use mode 1.
Adjacent token identity does not itself permit output reuse. That still
requires byte-equal packed inputs. The cold branch is modeled but not
timed separately. Validation (holdout.csv) uses layers 12 and 35 with
eight go tokens followed by eight stop tokens, and the first 16 tokens of
a Python example. Both inputs are new to this calibration. Every smaller
batch uses a prefix of the same 16-token reconstruction. A one-token prefix
measures projection cost only, not full decode with a KV cache.

Each prompt/layer/width gets one graph, one warmup and five paired shuffled
rounds (mt19937 seed 416 + width + layer). The shared guest is unpinned.
The setup measurement covers graph construction and weight copy from
already loaded memory. It excludes file reads and CPU initialization.
Median holdout setup was 3.174 ms, maximum 3.384 ms, separate from the
times below. The 64 MiB graph arena is discarded per case. This bounded
harness uses ggml_graph_compute_with_ctx and is not a long-running executor.

## Validation results

Median microseconds per pair of projections, 20 observations per width.
Wins count strict selector wins against native. Ratios are medians of
paired native time divided by selector time.

| Tokens | Token first | Row first | GGML | Selector | Wins | Ratio |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 2963.5 | 2991.5 | 3058 | 2955.5 | 20 | 1.0372 |
| 2 | 5929.5 | 5770 | 5485.5 | 5645.5 | 5 | 0.9754 |
| 4 | 11867.5 | 10254 | 10764 | 10264 | 19 | 1.0515 |
| 8 | 23568 | 19876 | 20072.5 | 19908.5 | 17 | 1.0121 |
| 16 | 46967.5 | 40178.5 | 39562 | 39624 | 11 | 1.0008 |

Across 100 validation rounds the selector won 72 against GGML, 62
against row first (median ratio 1.0023) and 86 against token first
(1.1342). Worst native/selector ratio 0.8727, best 1.3906. Methods
can execute identical kernels, so small timing differences include noise.
Five repeats on related prefixes do not establish a general speedup.
Next compare a simpler fixed policy against more independent inputs and
the deployed backend's actual batch sizes. No production changes.

## Verification and reproduction

All 100 calibration and 100 validation trials recorded zero maximum
absolute difference vs mode 0 for mode 2. Other modes required numeric
equality. Native.lean verifies vertical stacking, exclusion of the cold
graph and conditional selector correctness assuming each eligible kernel
is equivalent. It does not certify GGML or the ABI. An initial Lean
compile needed explicit arguments to List.map_append. The corrected
version passed Lean 4.12.0 with propext. 31 local tests passed.

Use fresh private directories for each option. Copy the sources specified
in LAYERS.md plus native.hpp and Native.lean. In each directory run:

```sh
D=/opt/noema/infer/lib/ollama
g++ -O3 -DNOEMA_NATIVE -std=c++17 layers.cpp -L"$D" -Wl,-rpath-link,"$D" \
  -l:libggml-cpu-armv8.2_1.so -lggml-base -o layers
/opt/noema/lean/bin/lean Native.lean
python3 layers.py --native
```

Use --holdout in the second directory. CSV columns are prompt, layer,
prefix length, round, setup microseconds (repeated), cumulative maximum
native error, order digits and elapsed microseconds by method index.
Analyze the committed archives from the repository root:

```sh
python ascension/native_summary.py
OPENBLAS_NUM_THREADS=1 python -m unittest discover -s ascension
```
