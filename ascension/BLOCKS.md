# Partial reuse of packed Qwen projections

**Decision** Keep the original full GGML dot product. Partial caching cost
more than whole-input caching even in the best repetitive example. This
is an isolated kernel comparison on [reconstructed states](LAYERS.md).
The reference replay has measurable error against the server. No production
integration, generation benchmark or quality claim.

## Design

Reuse the Oracle ARM64 environment, GGUF and 36-layer forward pass from
LAYERS.md. Each FFN input consists of eight 256-coordinate Q8_K blocks.
Compare all 292 bytes per block including scales and sums, within a layer,
against the immediately preceding token. Reset for every trace. Count a
partial hit only when one to seven blocks match. Keep the normal full
projections on the forward path to avoid changing later inputs.

Measure both gate and up matrices (11008 × 2048 each) at zero-based
layers 4 and 24. All four modes quantize, allocate output and write
results. Weights are resident. Exclude model I/O, prompt processing,
attention and final comparisons. No prior cache is supplied. Modes:

0. Full GGML dot of length 2048.
1. Same dot with a whole-input equality check and previous output copy.
2. Eight independent 256-wide GGML dots summed in increasing block order.
3. Same ordered sum with cached partials (704512 bytes for 2 × 11008 × 8
   floats). Includes cache initialization, comparison, hits and updates.

One shuffled warmup then five shuffled paired trials per prompt and layer,
mt19937 seed 711 + layer. Every timed output must equal its own uncached
baseline numerically. Mode 1 matched 0 and mode 3 matched 2. A different
reduction order changed results by up to 4.76837e−6 absolute (Python,
layer 4). An initial archive test assumed a 4e−6 bound and failed. The
test now records the measured maximum without imposing an accuracy policy.

## Results

Five prompts, 63 tokens, 2088 adjacent pairs across layers. Only the
16-token repeated echo control had any matches. Its 540 pairs included
20 whole hits and 197 partial hits, with 861 matching blocks in total.
Python, Portuguese, a number sequence and alternating words produced
zero matching blocks across 1548 pairs. These are small diagnostic inputs.

Median microseconds per full prompt for both projections. The last column
is the worst individual time for the partial cache.

| Prompt | Layer | Full | Whole cache | Tiled | Partial cache | Worst partial |
|---|---:|---:|---:|---:|---:|---:|
| Echo | 4 | 46143 | 38209 | 55106 | 45560 | 46159 |
| Echo | 24 | 46580 | 46587 | 53815 | 54956 | 56838 |
| Python | 4 | 31554 | 31809 | 36930 | 37877 | 39166 |
| Python | 24 | 31400 | 31214 | 37145 | 37919 | 38491 |
| Portuguese | 4 | 26459 | 26060 | 30647 | 31759 | 32515 |
| Portuguese | 24 | 26609 | 26908 | 31142 | 32069 | 32559 |
| Numbers | 4 | 37709 | 37813 | 44119 | 45041 | 46560 |
| Numbers | 24 | 38451 | 37271 | 44123 | 46137 | 46618 |
| Alternating | 4 | 40206 | 40680 | 47562 | 48579 | 49139 |
| Alternating | 24 | 40557 | 40649 | 46915 | 49346 | 50283 |

Across 40 no-hit paired trials, median elapsed ratios vs full were 1.0044
for whole cache, 1.1688 for tiled and 1.2020 for partial cache. Worst partial
ratio 1.2629. At echo layer 4, three whole hits and twelve partial hits
gave the whole cache a 17.2% median time reduction vs full. Layer 24 had
one partial hit and zero whole hits. Timing on a shared VM is noisy.

## Argument and verification

For a fixed row and block index i, a cache entry equals dot(i, previous[i]).
When the packed operands match, substitution gives dot(i, current[i]).
Otherwise recompute it. Each term is unchanged, so folding the same
combiner in the same order yields the same result. No associativity is
required. BlockCache.lean checks the conditional statement for arbitrary
pure operators. It assumes cache validity and does not certify the C++
implementation or equivalence to a differently ordered full dot.

## Replay

Follow LAYERS.md to stage and compile the replay, including blocks.hpp.
Copy BlockCache.lean into that same disposable directory. On an empty
run directory with the compiled executable and source files:

```sh
python3 layers.py --blocks > blocks.csv
/opt/noema/lean/bin/lean BlockCache.lean
```

From the repository root, run the archived summary and tests:

```sh
python ascension/block_summary.py
OPENBLAS_NUM_THREADS=1 python -m unittest discover -s ascension
```

Rows starting B contain prompt, layer, round, whole and partial counts,
maximum absolute difference between reduction orders, execution order,
then microseconds for modes 0–3. S rows contain prompt, tokens, total
whole hits, partial hits and matching blocks over all layers.
Lean 4.12.0 checked sameReduction with propext and Quot.sound. All 28
local tests passed. The original three-prompt replay also matched its
previous stdout exactly. Next investigate the cost of skipping comparisons
on nonrepeating input streams before considering any integration.
