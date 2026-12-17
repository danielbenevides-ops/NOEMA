# Research status — 2026-12-17
VM ARM64 4 OCPU, ~23 GiB RAM. Experimental files under /tmp/noema-meta-f36ii62k, not production. Existing noema-infer and noema-lab services not modified. Qwen2.5-Coder 3B Q4_K_M, 36 layers, 2048 embedding, 11008 FFN, research license (verify before commercial use).
## Results reported from VM
- Incremental population recount: ~1006–1035x vs full recount on synthetic sparse updates; not AI speedup.
- Q4_K decoder: 524288 sampled weights matched official GGML exactly.
- Gate effective rank estimates layers 0/12/24/35: 783/657/1214/710. Not true rank. Rank-64 approximate factorization retained 15.31% energy; rejected.
- Native language: sense/derive, dependency graph, C++ generation. 10000 updates, 20000 derived evaluations vs 20M dense; 0.1068 vs 5.962142 ms single synthetic trial. No strong incremental baseline yet. Overflow semantics unresolved.
- Genesis: 5 seeds, 58912 mutated candidates, 95.15 ms aggregate; 256/256 held-out per seed on (xy+x+y) mod 256. ~37.1M candidates/min extrapolated, not AGI. Genomes not persisted.
- Micro loop: 20M iterations in 33.07 ms, 36.29B/min extrapolated; compiler may eliminate equivalence check, NOT real evolutionary throughput.
- Lean: Meta, Persistent, Factor and Genesis proofs passed as reported; Language.lean failed on product type syntax, not certified.
- Octahedral connectivity, real hidden-state temporal sparsity, adaptive metacognition, cumulative transfer and full model acceleration remain unproven.
## Next steps
Reproduce raw results, archive source, add independent baselines and CI. Never treat the above as system-wide gains.

## Independent status audit · 2026-12-17 · #7

**Decision.** Keep Genesis as a small, deterministic replay reference. Remove
the micro loop from consideration as evidence for evolutionary throughput.
The historical figures above still describe the original VM only.

At [65be2e9](https://github.com/danielbenevides-ops/NOEMA/commit/65be2e9a75d094f5808c95c2c6ded15688a7cab2),
we tested whether the micro comparison adds measurable verification work
and whether Genesis reproduces the reported count and held-out results.
The [raw trials](status/replay.jsonl) include source blob IDs, toolchain,
normalized assembly hashes, execution order, program output and summaries.

| Work per trial | Min / median / worst (ms) | Extrapolated rate at median |
| --- | ---: | ---: |
| Genesis, 58,912 scored offspring across five seeds | 103.326 / 107.674 / 119.596 | 32.83 million offspring/min |
| Micro, 20 million loop iterations | 42.234 / 44.344 / 58.182 | 27.06 billion iterations/min |
| Unconditional control, same iteration count | 41.950 / 43.176 / 50.591 | 27.79 billion iterations/min |

Rates use 60 × count / elapsed seconds. The historical 95.15 ms and
33.07 ms give 37.149 million offspring/min and 36.287 billion iterations/min,
respectively. No sustained minute, cross-machine speedup or accepted
improvement rate was measured.

### Why the micro hypothesis failed

The [control](status/replay.py) changes only `if(old==newv)` to `if(true)`.
For unsigned 64-bit addition, reducing either intermediate sum modulo
2⁶⁴ changes it by a multiple of 2⁶⁴. Both groupings therefore yield
(a + b + c) mod 2⁶⁴. Here each operand is at most 255, so even the
unreduced sum is at most 765. The branch always succeeds and both programs
update the same counter and checksum on every iteration, starting from
the same RNG state. This is an arithmetic argument only, without Lean.

GCC emitted identical assembly after dropping file directives. All 22
runs returned checksum 7,649,992,882. The timing spread between these
identical builds illustrates noise. The counter labelled `accepted` counts
tautological matches. This loop performs no selection or fitness comparison.

### Genesis counting boundary

Each generation scores 128 − 16 = 112 offspring. Seeds 1–5 scored
4,144 / 17,248 / 8,512 / 13,664 / 15,344 respectively in every trial,
excluding 640 initial genomes. Each seed finished at 512/512 training
bits and 256/256 held-out pairs in [16,31]². Repeated seeds measure
timing variation over the same cases. They add no new test coverage.
The timer includes held-out scoring and some output formatting. The
program does not report unique genomes or accepted improvements.
No exhaustive equivalence, transfer or advantage over random search follows.

### Replay and next test

From the pinned checkout on Linux with Git, Python 3.12.16 and g++ 14.2.0
(Debian, AMD EPYC 9V74 x86-64, single-threaded programs, shared environment,
no CPU pinning), run

```sh
python3 docs/status/replay.py > /tmp/noema-status.jsonl
```

The script builds with `g++ -O3`, also emits assembly with `-O3 -S`,
and shuffles three fresh process launches per block for 11 blocks
(order seed 7, micro seed 42). It sums the five printed Genesis times
per block. Other standard libraries may order tied genomes differently.
A count mismatch stops the replay after printing the offending output.

Next, compare a bounded rewrite evaluator against this control using both
valid and invalid proposals (#3). Record rejected proposals, verified
equivalences and fitness improvements separately. Track independent
Genesis reproduction in #8 and random-search comparisons in #2.
