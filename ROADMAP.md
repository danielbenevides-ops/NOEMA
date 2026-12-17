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
- [x] Test unknown switch times and unequal costs on fresh seeds with a cost-matched control.
- [x] Run [live Genesis scheduling and exhaustive offline audit](metacognition/CYCLE2.md) with a restricted Linux x86-64 worker.
- [x] Compare [persistent batched search and adaptive restarts](metacognition/CYCLE3.md) on Genesis with exhaustive verification in the timer.
- [ ] Test the frozen restart rule on different targets and deadline ranges before integration.
- [ ] Add CI replay and validate portable worker isolation with whole-trial timeouts.
- [ ] Validate against real task traces and report independently accepted improvements per resource unit before considering integration.
- [x] Test [learned restart decisions](metacognition/CYCLE4.md) on three objectives at two evaluation caps.
- [x] Evaluate [finite-horizon planning](metacognition/CYCLE5.md).
- [x] Model [partial batches](metacognition/CYCLE6.md).
- [x] Verify budget arithmetic in Lean and run paired ARM64 Genesis trials.

- [x] Evaluate [cross-objective transfer with abstention](metacognition/CYCLE7.md).
- [ ] Compare fallback strategies on fresh targets and assess calibration.

- [x] Test [paired first-decision learning](metacognition/CYCLE8.md) on new functions.
- [ ] Collect more discordant training pairs and test later interventions separately.

- [x] Evaluate [selective acquisition after batches two and three](metacognition/CYCLE9.md).
- [ ] Vary pilots under equal total evaluation budgets.

- [x] Test [online source selection at equal caps](metacognition/CYCLE10.md).
- [ ] Compare validation gain per evaluation against disagreement-based selection.

- [x] Compare [validation gain per evaluation](metacognition/CYCLE11.md) against disagreement selection.
- [ ] Check validation headroom with richer state features before fitting.

- [x] Test [population telemetry and state refinement](metacognition/CYCLE12.md).
- [ ] Collect baseline errors separately from representative evaluation trials.

- [x] Test [online generation of correctable failures](metacognition/CYCLE13.md).
- [ ] Vary intervention timing on development seeds with a separate test panel.

- [x] Test [early stopping decisions](metacognition/CYCLE14.md) at generations 2, 4 and 8.
- [ ] Evaluate specialist selection from early search features on new objectives.
