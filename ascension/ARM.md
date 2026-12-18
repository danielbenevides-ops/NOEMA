# ARM64 recurrent replay and guard verification

Linux guest on Oracle Cloud (Ubuntu GCC 15.2.0, aarch64 kernel 7.0.0-1015-oracle),
single process, unpinned, shared host. No production calls. NumPy unavailable
in the VM interpreter. Exported the first archived local winner (seed 800,
103524, radii 1.4 and 1.4) locally and staged only benchmark inputs and
source in an isolated temporary directory. Synthetic embeddings from
mt19937(800), 938 real ROADMAP bytes. This measures the recurrent kernel
and state writes only, excluding setup, readout, training and search.

## Reproduce

From repository root with cycle 5 Python dependencies on the preparation host:

```sh
d=$(mktemp -d)
OPENBLAS_NUM_THREADS=1 python ascension/pack_vm.py > "$d/weights.bin"
cp ROADMAP.md ascension/arm_replay.cpp ascension/Guard.lean "$d/"
```

Copy those four files to a private disposable ARM64 directory and run there:

```sh
sha256sum weights.bin ROADMAP.md
g++ -O3 -std=c++17 -ffp-contract=off arm_replay.cpp -o replay
./replay
/opt/noema/lean/bin/lean --version
/opt/noema/lean/bin/lean Guard.lean
```

Weights SHA256 ad53fe110c0de6f72fa7343f1a60092981dbe3950ef8c77b152be56fb14b5b1c.
Text SHA256 42f7b6ae97ac1d30c888f7f5943d77fd32321d108854f5976e669a05964ead5c.
The export and decoder are specific to this frozen wiring and little-endian float32.

## Results

One warmup per method, 21 shuffled paired trials in arm.csv. Order digits
index the following rows. Times are ms per full sequence.

| Index | Execution | Median | Worst |
|---|---|---:|---:|
| 0 | Full 96 × 96 | 3.274053 | 3.309373 |
| 1 | Two diagonal 48 × 48 blocks | 1.271965 | 1.297645 |
| 2 | Four active 8-row groups per column | 1.320885 | 1.361246 |

The two-block path won 21/21 in the final run. Ratios of medians are
2.574× vs dense and 1.038× vs the smaller sparse groups. Fewer multiply
adds did not ensure faster execution. The earlier two-way pilot
(arm-pilot.csv) had timing spikes and two losses for split. An intermediate
three-way logger omitted the sparse time and was discarded before rerun.
No claim about Qwen or an optimized vendor BLAS.

For W = diag(A,B) and h = (u,v), Wh = (Au,Bv) by block multiplication.
Dropping further all-zero groups preserves each sum. Starting at zero,
identical embeddings and componentwise tanh preserve equality by induction.
The kernels retain column order for every nonzero term. All 90,048 float
values compared equal per trial (numeric equality, not a bitwise guarantee).

Lean 4.12.0 checked four integer theorems on ARM64. See lean-vm.txt for
axioms. jointGuard combines the three validation thresholds. Neither the
Python implementation nor held-out performance is certified. Independent
local replay checked 192 proposals and 48 choices. 21 local tests passed.
Next replicate on multiple controllers and compare with optimized GEMV.
