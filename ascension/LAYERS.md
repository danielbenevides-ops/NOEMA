# Qwen intermediate FFN replay on Oracle ARM64

**Decision** Keep dense evaluation for ordinary inputs. A prototype can
skip repeated gate and up projections in a narrow repeated-token control.
No end-to-end speedup or quality claim.

## What was measured

The [original probe](QWEN.md) exposed final token vectors. This experiment
independently reconstructs all 36 transformer blocks from that pinned GGUF.
It does not tap the production runtime. Token IDs and per-token reference
outputs come from a separate disposable llama-server using the same model.
Reference vectors travel through a local pipe and stay in memory. Only
summary statistics are retained.

layers.cpp streams one matrix at a time using GGML Q4_K/Q6_K × Q8_K CPU
dot products, RMS normalization, 16 query heads sharing two KV heads,
split-half RoPE, causal softmax with FP16 K/V storage, residuals and gated
SiLU FFNs. Each measurement is immediately after FFN input normalization.
The reference comparison uses final normalized vectors before the vocabulary
projection. Scalar attention and reduction order can differ from the runtime.
No intermediate ground truth or logits were available.

| Prompt | Tokens | Layer transitions | Smallest changed count | Packed repeats | Worst final relative L2 |
|---|---:|---:|---:|---:|---:|
| Repeated echo | 6 | 180 | 810 | 14 | 4.75% |
| Code | 5 | 144 | 2048 | 0 | 3.77% |
| Portuguese | 6 | 180 | 2048 | 0 | 4.10% |

All 17 final cosine similarities exceeded 0.999 (minimum 0.999155).
These errors rule out exact equivalence with the installed server.
The observed counts apply to this reference implementation only.
Neither the initial replay nor the reuse run found a transition with at
most 128 changed coordinates. Input repetition after Q8_K packing occurred
only at zero-based layers 1 through 13 of the repeated prompt.

## Exact reuse within the replay

For a fixed layer and deterministic gate and up operators, equal packed
operands imply equal ordered output pairs by substitution. The initial
token is always computed. A hit compares the full eight 292-byte Q8_K
blocks including scales and sums. Copy the last computed projection pair
on equality, otherwise recompute. Induction preserves the cache invariant
even for consecutive hits. Reset on layer, sequence or weight change.
This does not justify caching the residual stream or attention.

For every layer with a hit we also executed a compacted batch, expanded
the results and required both full output arrays to compare numerically
equal to the unmodified projections. Fourteen hits correspond to 28
potentially avoided projections. The experiment ran both paths for checking,
so this is not a time saving. Two abstract cache lemmas compiled without
axioms on Lean 4.12.0 (reuse-lean.txt). They assume pure operators and do
not verify the C++ ABI or floating point behavior.

## Reproduce

Use the same Oracle environment as QWEN.md with GCC 15.2.0. The native
bindings are specific to the installed GGML build and ARM CPU library.
From the repository root stage only source in a fresh temporary directory.

```sh
d=$(mktemp -d)
cp ascension/{layers.cpp,blocks.hpp,adaptive.hpp,layers.py,qwen_input.py,qwen_states.py,Reuse.lean} "$d/"
cd "$d"
D=/opt/noema/infer/lib/ollama
g++ -O3 -std=c++17 layers.cpp -L"$D" -Wl,-rpath-link,"$D" \
  -l:libggml-cpu-armv8.2_1.so -lggml-base -o layers
python3 layers.py
/opt/noema/lean/bin/lean Reuse.lean
```

Each stdout line has prompt name, token count, 36 semicolon-separated
triples (minimum changed coordinates, sparse pairs, packed repeats),
then one cosine:relative-L2 pair per token. layers.jsonl preserves those
numbers in layers and reference arrays. Run the local archive tests with
OPENBLAS_NUM_THREADS=1 python -m unittest discover -s ascension.

Next compare direct runtime callbacks to the replay on more prompts and
time packed comparisons including cache maintenance before enabling reuse.
