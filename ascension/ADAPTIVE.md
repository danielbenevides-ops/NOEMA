# Qwen prefill · row order and guarded reuse

**Decision** Advance row-first execution to larger prefill tests. Keep
the optional reuse check experimental. A single token at decode time
offers no opportunity to share weight reads across tokens.

## Design

Same Oracle ARM64 VM, GGUF, GGML CPU operators, GCC 15.2.0 and independent
[36-block reconstruction](LAYERS.md) as the [block study](BLOCKS.md).
Replay both gate and up projections at zero-based layers 4 and 24. Reuse
the five previous prompts plus a mixed run of identical tokens and a new
Python loop. All 9–16 inputs at one layer are already available. Inputs
are reconstructed, not direct captures of production buffers.

| Mode | Work order | Reuse rule |
|---|---|---|
| 0 | Token first | Always recalculate |
| 1 | Token first | Compare adjacent packed vectors |
| 2 | Weight row first | Always recalculate |
| 3 | Weight row first | Compare packed vectors only after equal adjacent token IDs |

Row-first execution quantizes the batch up front, then applies one weight
row to all participating tokens before advancing. The packed batch requires
2336 bytes per token plus indexing and container overhead. Each output
still calls the same 2048-wide GGML dot product. Changing traversal order
preserves each independent result D(weight[row], input[token]). In mode 3,
a repeated ID only enables comparison. Equality of all packed bytes permits
substitution for identical weights. Copy skipped outputs in token order,
so consecutive skips inherit the most recent computed result. The first
token always runs. All state resets per call.

Lean 4.12.0 verified rowFirst and guardedReuse without axioms. These lemmas
express index equality and single-step substitution assuming a valid cached
value. They do not certify C++ memory behavior or runtime model equivalence.

## Measurements

One warmup and five paired shuffled trials per prompt and layer, mt19937
seed 812 + layer. Single process on a shared guest. Timings include
allocation, packing, plan construction, checks and output writes. Model
loading, attention, tokenization and result comparison are excluded.
All four modes compared numerically equal to mode 0 on all 70 timed
rounds. A ratio above 1 favors the second mode.

| Comparison | Wins / rounds | Median paired ratio | Worst | Best |
|---|---:|---:|---:|---:|
| 0 / 2 | 67/70 | 1.179 | 0.620 | 1.824 |
| 0 / 3 | 66/70 | 1.182 | 0.605 | 1.820 |
| 1 / 3 | 63/70 | 1.170 | 0.790 | 1.583 |
| 2 / 3 | 34/70 | 0.999 | 0.778 | 1.305 |

Only echo at layer 4 skipped any tokens (3 of 16). Its 0/2/3 median
times were 47.637/40.042/32.517 ms. There the paired 2/3 ratio was
1.236 at the median. Across the other 65 trials mode 3 won 29 times
over mode 2 with median ratio 0.998. On numbers at layer 24, mode 3
took 41.902 ms vs 32.771 ms for mode 2 at the median. Timing outliers
and repeated measurements on only seven inputs limit generalization.
These are projection results against a per-token GGML implementation.
No optimized batched GEMM comparison or model-wide speedup established.

## Reproduction

Follow LAYERS.md to stage the source in a fresh private VM directory and
build the executable. Run the following there, copying Adaptive.lean too.

```sh
python3 layers.py --adaptive > adaptive.csv
/opt/noema/lean/bin/lean Adaptive.lean
```

CSV fields are prompt, layer, tokens, equal packed pairs, guarded skips,
round, order digits, then microseconds for modes 0–3. From repository root:

```sh
python ascension/adaptive_summary.py
OPENBLAS_NUM_THREADS=1 python -m unittest discover -s ascension
```

30 local tests passed. Next compare against the native batched matrix
operator and vary batch width, including single-token decode as a control.
