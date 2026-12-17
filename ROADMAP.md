# Roadmap
Five parallel fronts:
1. Language/compiler: typed CIR, parser, checked arithmetic, differential execution, native backend; fix Language.lean and differential test compiler.
2. Genesis: persist genomes, exhaustive 8-bit tests, cumulative learned instructions, multi-task transfer and random-search control.
3. Evolution/formal: typed rewrite rules, reusable Lean certificates, bounded mutation engine, real candidate throughput, independent evaluator and rollback.
4. Ascension/neural: Qwen hidden-state traces, differential projection, octahedral K2,2,2 graph vs matched baselines, model quality tests; no weight changes until validated.
5. Runtime/metacognition: budget allocation, reproducibility, archive, CI and isolated workers; compare adaptive scheduler to fixed baseline.
Milestones: reproducible baseline -> certified transformations -> cumulative transfer -> integrated runtime. Billions/min and 10000x are hypotheses.

## Front 5 · reproducible baseline ([#5](https://github.com/danielbenevides-ops/NOEMA/issues/5))

- [x] Archive a [paired synthetic scheduling experiment](metacognition/README.md) with a fixed budget and deterministic replay.
- [ ] Test unknown switch times and unequal costs on fresh seeds with a cost-matched control.
- [ ] Add CI replay and an isolated worker with independently enforced CPU, memory and time limits before running candidate code.
- [ ] Validate against real task traces and report independently accepted improvements per resource unit before considering integration.
