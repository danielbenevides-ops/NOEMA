# Cycle 5 · Constrained dual reservoirs

Keep the fixed baseline. The validation guard reduced short-task failures
on fresh weights but did not prevent them. No production change.

[Protocol](https://github.com/danielbenevides-ops/NOEMA/issues/4#issuecomment-7816427760).
Reuse cycle 4 tasks and ridge fitting. For round i=0..11 use seeds 600+i
and 700+i for selection (1024 symbols per sequence), then 800+i for
transfer (2048 symbols per sequence). Each seed has independent train and
evaluation streams. Refit the readout on new weights. No test-driven rollback.

Fixed uses 96 units at radius 1.4. Split uses two independent 48-unit
blocks sharing a six-group wiring code, each group now eight units wide.
Each block has 32 inputs per row, total 3072 allowed coefficients versus
6144 fixed. This changes connectivity and capacity together. The joined
readout sees 96 features. Dense NumPy kernels still execute zeros.
The characteristic polynomial of a block diagonal matrix factors as the
product of the block polynomials, so the full radius is the larger block
radius. Distinct radii do not prove distinct memory durations.

Start split at (1.4,1.4). Local search changes wiring or a radius pair
from {0.8,1.1,1.4} × {1.4,1.7,2.0}. Uniform random samples the same space.
Each policy proposes eight distinct alternatives per round. Reject if any
mean validation accuracy at lag 3, lag 5 or delayed XOR drops over one
percentage point against fixed. Maximize mean accuracy at lags 7 and 9.
Return fixed unless strictly better and eligible. Free columns in raw data
rerank identical pools including fixed without this guard. Local proposals
still depend on guarded history, so this isolates only the final ranking.

## Results

Mean held-out top-1 accuracy (%). Violations count rounds exceeding the
one-point short-task limit on at least one task. Worst is the largest
individual short-task deficit in points. Bytes is an exploratory follow-up
after selection, training on README.md and testing on ROADMAP.md (937 targets
per initialization, same document across rounds, revision a9529a4).

| Method | Long mean | Violations / 12 | Worst | Bytes |
|---|---:|---:|---:|---:|
| Fixed | 37.87 | 0 | 0 | 25.19 |
| Uniform split | 36.84 | 6 | 6.56 | 25.57 |
| Local guarded | 38.08 | 4 | 2.45 | 24.90 |
| Local free | 39.03 | 8 | 10.87 | 24.20 |
| Random guarded | 37.57 | 5 | 6.56 | 25.36 |
| Random free | 38.72 | 10 | 13.71 | 24.26 |

Local beat fixed on long mean in 5/12 rounds (worst −2.35 points).
Against random it won four, tied three and lost five. Of 96 proposals
per method, 50 local and 71 random failed the guard. Strict validation
incumbent replacements numbered 14 and 3 respectively. Local returned
fixed zero times, random twice. No robust superiority demonstrated.
Next test worst-seed constraints on more training initializations.

## Reproduce

Local Linux x86_64 AMD EPYC 9V74 guest, Python 3.12.16, NumPy 2.3.5,
SciPy 1.17.0, OpenBLAS 0.3.30. Four processes. No Oracle VM or Qwen run.

```sh
export OPENBLAS_NUM_THREADS=1
python -m unittest discover -s ascension
python ascension/multiscale.py > /tmp/noema-multi5.jsonl
cmp /tmp/noema-multi5.jsonl ascension/multiscale.jsonl
python ascension/multiscale.py --summary < ascension/multiscale.jsonl
python ascension/byte_probe.py > /tmp/noema-bytes5.jsonl
cmp /tmp/noema-bytes5.jsonl ascension/bytes.jsonl
```

19 tests passed. Both the dual experiment and previous transfer benchmark
reproduced byte-for-byte. Validation and test counts follow 3,5,7,9,XOR.
Logs give code, radius pair and validation utility (−1 for rejection).

Guard.lean is an **uncompiled draft**. Run Lean 4.12 on it and inspect
the printed axioms before certification. With equal sequence lengths,
one percentage point permits floor(n/100) lost correct predictions pooled
across the two seeds, i.e. 20 for both 2042 and 2038 targets. The draft
addresses integer counts and fallback only. It does not verify Python
floating-point execution or guarantee transfer.
