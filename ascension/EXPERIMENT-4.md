# Issue 4 · Temporal sparsity and differential projection

**Decision** Keep dense execution as default. Test the hypothesis that a fixed linear
projection can exploit exact temporal repeats cheaply enough to beat both dense
GEMV and unconditional incremental updates. No evidence yet for Qwen deployment.

## Reproduce

Run from the repository root at this PR revision. Data inputs are the unmodified
README.md and ROADMAP.md from 65be2e9. Linux x86_64 guest reporting AMD EPYC
9V74 80-Core Processor, Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, OpenBLAS
0.3.30 (both libraries, SkylakeX dispatch), one BLAS thread, no CPU pinning.

```sh
export OPENBLAS_NUM_THREADS=1
python -m unittest discover -s ascension -p test_differential.py
python ascension/differential.py > /tmp/noema-4.jsonl
python ascension/summary.py < /tmp/noema-4.jsonl
python ascension/summary.py < ascension/trials.jsonl
```

Summary columns are case, seed, mean changed coordinates, best dense median,
incremental median, hybrid median, dense/hybrid ratio, worst hybrid time,
maximum hybrid absolute error, hybrid correct count and maximum top-1
disagreement count across methods (last field only meaningful for reservoir).
Times are ms per sequence. Archived JSONL records all five times in ns per
method and case, plus errors and fallback counts.

For a local trace use `python ascension/differential.py --trace /tmp/layer.npz`.
Provide finite float32 arrays W [outputs, inputs] and states [tokens, inputs]
at the actual input of that projection, after any normalization. Use a single
sequence and fixed layer per file. Keep weights and traces outside Git.
The external path measures projection error only.

## Equivalence and failure boundary

For fixed W and S = {j | x[t,j] ≠ x[t−1,j]}, subtract the two finite dot
products for output i. Distributivity gives

    y[t,i] − y[t−1,i] = Σ_j W[i,j] (x[t,j] − x[t−1,j])
                      = Σ_{j in S} W[i,j] (x[t,j] − x[t−1,j]).

Every omitted term vanishes. Starting with a dense anchor, induction proves
equality over the reals, including after any dense reset. Apply this before
SiLU. No nonlinear operation is moved across the sum. Cost per incremental
step is O(n + m + m|S|) for m outputs and n inputs, including change detection
and output copy. No thresholding of small values.

This argument provides no float32 or Lean certificate. For W=[1], a transition
from 2^26 to 1 rounds the SAXPY coefficient to −2^26 and returns 0 instead of 1.
The test pins this failure. Padding with 15 unchanged zeros would also defeat
the hybrid guard. Dense fallback limits work, not drift. Compare with float64
matrix multiplication on the same float32 operands. No production changes.

## Controls and observations

Reuse the 11008 × 2048 gate dimensions and Gaussian input design of
activation.cpp. Its hardcoded Q4_K file reader and independent inputs cannot
supply temporal traces. Here weights are random Gaussian scaled by 1/√2048,
with 32 states and exactly k resampled coordinates per step in these runs.
Separately, fit a ridge readout (penalty 1) on a frozen 128-unit tanh reservoir
using README bytes. Reset on held-out ROADMAP bytes and predict the next byte
from each of 937 states. These texts share vocabulary and topic. This is a
small diagnostic, with no claim about generalization or Qwen.

Seeds 42, 137 and 911 use the same fixed cutoff without tuning. Warm each
method once, shuffle order each of five rounds, include first dense projection,
output allocation, change detection where applicable and all updates. Exclude
training, layout conversion, reference computation and scoring. Compare per-token
BLAS in both memory layouts, taking the faster median per seed. Incremental
uses contiguous columns and BLAS SAXPY. Hybrid takes that same path up to
1/16 changed, then uses dense column-major GEMV above that limit. Holding both
layouts for the benchmark costs extra memory. No batched prefill comparison.

| Input | Dense ms | Incremental ms | Hybrid ms | Dense / hybrid | Worst hybrid ms |
|---|---:|---:|---:|---:|---:|
| Synthetic k=0 | 70.33–78.49 | 2.83–3.21 | 2.66–2.90 | 26.48–28.78 | 3.18 |
| k=8 | 70.77–75.83 | 3.26–3.73 | 3.12–3.54 | 20.80–22.88 | 4.20 |
| k=128 | 70.31–74.67 | 13.66–14.51 | 13.84–14.28 | 5.05–5.23 | 14.42 |
| k=2048 | 70.67–74.66 | 174.38–180.28 | 69.88–78.66 | 0.95–1.02 | 89.41 |
| Reservoir | 2.41–2.50 | 80.28–83.49 | 4.02–4.17 | 0.59–0.61 | 4.45 |

Ranges span seed medians or paired ratios. Worst is the maximum individual
hybrid run. At k=8 and k=128 both sparse paths execute the same updates.
Their small differences give no consistent advantage. Maximum hybrid absolute
error across all cases was 1.714e−5 rounded. All 128 coordinates changed on
every reservoir transition. Detection overhead persisted even with 936/936
fallbacks per seed. All four methods agreed with float64 top-1 on every
held-out prediction (260, 272, 262 correct respectively out of 937).
These are 300 timed executions, zero evolutionary candidates and zero accepted
mutations. Four tests passed. No model-wide speedup measured.

**Next hypothesis** A sequence-level dense bypass may avoid repeated detection
when changes stay dense. First obtain authorized Qwen traces on independent
prompts, compare per-layer counts and drift, then check logits and task quality
before considering any integration. Matched topology trials remain open.
