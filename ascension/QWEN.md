# Qwen token-state probe on Oracle ARM64

**Decision** Keep dense execution for the measured final states. None of
115 adjacent token pairs satisfied the [cycle 1](EXPERIMENT-4.md) cutoff
of at most 128 changed coordinates. Repeated token identity alone is unsafe
as a proxy for equal contextual outputs.

## Protocol

Use the pinned Qwen2.5-Coder 3B GGUF identified by the local Ollama
manifest digest in qwen_states.py. A separate llama-server instance runs
CPU-only on a temporary Unix socket, pooling disabled and embedding
normalization disabled. The probe reads the final per-token vectors exposed
by /embedding. These are runtime outputs serialized as JSON, not raw
intermediate FFN buffers or autoregressive generation traces.

For comparison, tokenize each prompt without added special tokens. Read the
corresponding 2048-dimensional Q6_K rows via the installed GGML decoder
(8 blocks × 210 bytes). Reconstruct the first attention input using the
GGUF block-0 normalization scale g and epsilon ε, componentwise
gᵢ xᵢ / √(Σ xⱼ² / 2048 + ε). The reference uses double arithmetic followed
by float32 rounding. It does not claim bit equality with fused kernels.
Embedding lookup and RMS normalization are deterministic functions of
the token at this stage, so consecutive identical IDs give identical inputs.
Attention can change this downstream.

## Observations

| Prompt | Tokens | Input minimum changed | Final minimum changed | All 2048 changed at output |
|---|---:|---:|---:|---:|
| Repeated echo | 32 | 0 | 1949 | 29/31 |
| Python | 24 | 2043 | 2048 | 23/23 |
| Portuguese | 27 | 2043 | 2048 | 26/26 |
| Arithmetic | 36 | 2043 | 2048 | 35/35 |

Across the repeated prompt all 31 input transitions were exactly unchanged.
For the other three prompts no input transition met the sparse cutoff.
One repeated output pair had 1949 coordinates change but none by more than
0.001. Thresholding those differences would be approximate. No quality
or model speedup inference follows. Four short prompts cannot characterize
all inputs or intermediate layers. Next capture pre-FFN states in an
instrumented offline runtime and check logits before approximating.

## Reproduction

Oracle ARM64, Python 3.14.4, installed llama-server and libggml-base in
/opt/noema/infer/lib/ollama, 2 CPU threads, 512 context, one slot.
From repository root with the same model already installed:

```sh
d=$(mktemp -d)
cp ascension/qwen_{states,input}.py "$d/"
(cd "$d" && python3 qwen_states.py) > "$d/results.jsonl"
cmp "$d/results.jsonl" ascension/qwen.jsonl
```

Only transition summaries are archived. Each triple contains the exact
changed count as returned, count above absolute 0.001, and L2 norm of
the difference divided by L2 norm of the current vector. The suffix
_input denotes reconstructed input. Three runs of the final-state part
matched exactly, the third also measured inputs. No model blobs, service
logs or full activations are committed. A different runtime or CPU kernel
can change numerical results.
