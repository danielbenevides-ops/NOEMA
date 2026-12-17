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

## Front 5 · synthetic scheduling, 2026-12-17
[Experiment and raw data](../metacognition/README.md) on Linux x86_64, separate from the VM above. Across 64 held-out seeds, UCB1 beat the calibrated fixed arm after a midpoint reversal (355.77 vs 255.94 mean hits per 512 decisions), lost under stable rates (364.59 vs 409.91) and showed little difference under equal rates (255.56 vs 255.30). Five local tests passed including byte-for-byte replay. No real candidate, speedup or general metacognition claim. Worker isolation and CI remain open.

## Front 5 · live Genesis and variable costs, 2026-12-17
[Cycle 2](../metacognition/CYCLE2.md) rejected the 64-action window as a default. Under random synthetic reversals it averaged 99.45 hits vs 110.89 for cumulative cost-aware UCB. With live Genesis, cumulative UCB solved 45/64 groups, window 44, single search 42. All 91 distinct held-out winners across policies passed all 65,536 byte pairs. Single search had lower median elapsed time than UCB. No established speedup or promotion. Linux x86-64 worker restrictions tested locally, CI and portable isolation still open.

## Front 5 · persistent Genesis batches, 2026-12-17
[Cycle 3](../metacognition/CYCLE3.md) measured 48.135 verified successes/s for restarting after an unimproved eight-generation batch vs 28.392 for persistent batched single search (1.695×, paired block bootstrap 95% interval 1.189–2.357). The rule lost two of twelve blocks. 96 seed groups repeated three times on one target, 32 ms search cutoff, lifecycle and exhaustive validation included in elapsed time. Python cross-check agreed on all 182 distinct credited genomes. No system-wide claim, no promotion. Next test transfer across targets and deadlines.

## Front 5 · learned restarts, 2026-12-17
[Cycle 4](../metacognition/CYCLE4.md) yielded 130/288 exact successes for learned decisions, 131 fixed stagnation and 113 single. Single won both square budgets. No promotion. Training separately per target cost 1,330,800 evaluations.

## Front 5 · finite horizon
[Cycle 5](../metacognition/CYCLE5.md) achieved 125/288 vs 131 stale8 and 132 one step. Local only. Lean draft unverified.

[Oracle follow-up](../metacognition/CYCLE5.md#oracle-arm64-follow-up) validated three Lean budget lemmas and two matching 96-request ARM64 runs excluding timing.

[Cycle 6](../metacognition/CYCLE6.md) on Oracle ARM64: partial planning 40/96, previous 33, single 35, stale8 40. Lean tailIndex passed. Retain stale8 as control.

[Cycle 7](../metacognition/CYCLE7.md) on Oracle ARM64. Guarded transfer 63/144, pooled 64, target trained 65, fixed 63, single 53. No benefit from the uncertainty fallback observed.

[Cycle 8](../metacognition/CYCLE8.md) on ARM64. First-decision error learning tied stale8 at 79/144 on new functions. Reset-first scored 80. No promotion.

[Cycle 9](../metacognition/CYCLE9.md) ARM64: 20 vs 12 informative pairs, 97/144 vs 95 for first-24, tied fixed. Live replay matched.

[Cycle 10](../metacognition/CYCLE10.md) ARM64: equal acquisition caps. Novel tasks saturated. Stress transfer averaged 20.344/144 with Thompson vs 21 fixed. Retain fixed control.

[Cycle 11](../metacognition/CYCLE11.md) Oracle ARM64 validation gain averaged 92.344/144 vs fixed 93. No validation headroom at current state resolution.

[Cycle 12](../metacognition/CYCLE12.md) ARM64: five population signals tied base at 31/72 on new functions. Hindsight maximum 35. Development had zero headroom even by trajectory.

[Cycle 13](../metacognition/CYCLE13.md) Oracle ARM64: adaptive acquisition found one correctable error vs two cyclic. All policies tied fixed at 47/72 for the learned comparison. Keep fixed.

[Cycle 14](../metacognition/CYCLE14.md) ARM64: pooled timing matched stale8 at 29/72. XOR specialist 31, fixed generation 2 scored 32. Retain controls.
