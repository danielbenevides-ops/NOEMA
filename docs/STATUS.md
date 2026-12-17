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

## NOE feasibility #21
[Migration study and reproducible pilots](../research/noe/README.md). Defer a complete rewrite. The current graph language handles counter arithmetic and ranking margins. An isolated checked-i64 extension matched a rational oracle on 10,003 three-way decisions. A two-way audit found 15 winner changes vs floating-point ordering across 1,258,884 input pairs. State, self-hosting, performance, version 0.36 provenance and end-to-end equivalence remain open. No runtime replacement.
