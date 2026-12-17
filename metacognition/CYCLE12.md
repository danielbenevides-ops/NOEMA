# Cycle 12 · Population signals and decision headroom

**Retain the original rule.** Five new observations produced no transfer gain. Across development, just six of 72 pairs had different outcomes. The fixed policy picked the successful action in all six. Even a separate decision per trajectory could not improve the 48 successes. On fresh targets the same rule missed four opportunities.

## Protocol

Oracle Linux ARM64, Python 3.14.4, g++ 15.2.0 -O3, nice 10. Evaluate intervention after three uninterrupted batches of eight generations. Keep or restart once, then use stale8, cap 8192 scored genomes. Two live runs per seed check the same initial history. Score learned rules offline against the paired outcomes. Each credit requires the independent exhaustive byte oracle. No deployment.

Optional [telemetry](../runtime/metrics.inc) counts distinct 24-byte elite genomes among 16, computes Shannon entropy of 128 training scores in millibits, and leaves the PRNG untouched. Speed is latest score gain per batch, acceleration the difference of successive gains and stale the number of consecutive flat batches. Entropy is over scores, not semantics. Early success has state none and is excluded from threshold fitting.

Replay [difference](sense_difference.csv), [product](sense_product.csv) and [mixed](sense_mixed.csv), seeds 400000+128i, i=0…23. All 72 state, cost and outcome pairs matched cycle 9. Fit a separate binary refinement of the base state for each feature above its training median. Full-data thresholds were 16, 1676, 0, 0 and 2 respectively. The elite-count split was degenerate. Within a cell maximize paired hits, ties use stale8. Refit medians and margins for each leave-one-task-out fold. All six rules scored 48/72 in sample and 48/72 across folds. [Frozen base on ties](https://github.com/danielbenevides-ops/NOEMA/issues/5#issuecomment-7817381993).

## New seeds and objectives

Seeds 800000+128i. Pair maximum assumes knowledge of outcomes after execution.

| Target mod 256 | Keep | Reset | Fixed and each fitted model | Pair maximum |
|---|---:|---:|---:|---:|
| [xy−2x](sense_minus.csv) | 1 | 2 | 1 | 3 |
| [(x XOR y)+y](sense_bitadd.csv) | 9 | 8 | 8 | 9 |
| [x²−y](sense_curve.csv) | 22 | 23 | 22 | 23 |
| Total | 32 | 33 | 31 | 35 |

At seeds 802688 and 802944 on minus and 800768 on curve, a restart after gain5 would have helped. At 802048 on bitadd, keeping after flat6 would have helped. This is retrospective evidence only. Oracle identities use distributivity, commutativity of XOR and adding 256 before byte projection.

The development pool lacked examples of baseline mistakes. Next collect such examples on separate training seeds and reserve a representative untouched evaluation pool. Do not infer that the signals have no value from these ties.

## Reproduce

```bash
set -eu
tmp=$(mktemp -d)
for t in difference product mixed minus bitadd curve; do
  nice -n 10 python3 -m metacognition.perception "$t" > "$tmp/$t.csv"
  cmp "$tmp/$t.csv" "metacognition/sense_$t.csv"
done
python3 -m metacognition.perception report
python3 -m unittest metacognition.test_perception
/opt/noema/lean/bin/lean runtime/Budget.lean
```

288 live branches, two new tests on ARM64 and 39 tests locally. Lean 4.12 verified splitCeiling using propext and Quot.sound. The sum of child-cell maxima bounds the parent maximum from above. This guarantees no decrease in best attainable training hits, without a guarantee on unseen data.
