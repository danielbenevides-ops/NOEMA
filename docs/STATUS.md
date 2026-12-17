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

## Ascension · Issue #4
[Temporal projection experiment](../ascension/EXPERIMENT-4.md) · All 128 reservoir coordinates changed on every held-out transition. Dense BLAS won there. Synthetic sparse gains did not consistently beat the incremental control. Float32 cancellation counterexample recorded. Qwen traces and model quality remain open.

[Octahedral reservoir comparison](../ascension/TOPOLOGY.md) · K₂,₂,₂ lost next-byte accuracy against each matched control in 14 of 20 seeds. Short recall saturated. Longer delays gave mixed results. No topology selected.

[Radius and topology search](../ascension/SPECTRAL.md) · On synthetic lag-7 recall, local evolution beat fixed octahedral wiring on average at both tested search radii. Both paired intervals against random search include zero. No deployment or transfer claim.

[Joint evolution and transfer](../ascension/TRANSFER.md) · Selection on lag 7 improved long recall but reduced average transfer to 73.12% vs 76.32% fixed. Keep joint search experimental.

[Dual reservoirs](../ascension/MULTISCALE.md) · Guarded local selection exceeded the short-task limit on 4/12 new seeds. No promotion. Lean integer guards verified on ARM64. See [replay results](../ascension/ARM.md).

## Ascension · Cycle 6
[Module search](../ascension/MODULES.md) did not beat random transfer. [ARM dispatch](../ascension/DISPATCH.md) matched the specialized 48+48 kernel after calibration. [Qwen probe](../ascension/QWEN.md) measured 115 final-state transitions, none sparse enough for the exact incremental policy. Intermediate FFN and logits validation remain open.

[Intermediate Qwen replay](../ascension/LAYERS.md) · 36 reconstructed blocks, 14 packed repeats in 504 layer transitions, all in a repetitive control. Final relative L2 error reached 4.75% vs the server. Two abstract cache lemmas compiled. No deployment.

[Packed block experiment](../ascension/BLOCKS.md) · Partial caching increased median paired time by 20.2% on no-hit prompts. Only a repeated token produced hits. Keep full GGML projections. Lean verified fixed-order substitution.

[Adaptive prefill](../ascension/ADAPTIVE.md) · Row-first projections won 67/70 paired trials against per-token GGML. Guarded reuse added no consistent advantage outside one repetitive case. Native batched comparison remains open.

[Native batch comparison](../ascension/NATIVE.md) · On held-out prefixes the selector won 72/100 vs single-thread GGML but median paired ratio was only 1.0127. Two-token median favored GGML. Keep experimental.

[Clocked and delayed hierarchy](../ascension/CLOCK.md) · Local delayed search averaged 81.64% long recall with 75% recurrent MACs. Double bypass scored 88.69% with one short regression. Explicit history reached 100%. No promotion.

[Temporal interactions](../ascension/INTERACTIONS.md) · Learned products solved four synthetic tasks at lags 11 and 19 after supervised refitting. At lag 27 recall was 49.87% vs 100% for a 96-bit register. No general transfer claim.
