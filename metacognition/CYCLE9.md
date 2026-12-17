# Cycle 9 · Selective learning beyond the first batch

Keep stale8 as control. Selection found more informative pairs and recovered two product solves over the first-24 control. Its decisions matched the fixed rule. The evidence does not establish a new best policy.

## Protocol

Oracle ARM64, Linux, Python 3.14.4, g++ 15.2.0 -O3, nice 10. Use 8192 scored genomes including 128 per start. Continue for two or three eight-generation batches without a restart. Compare keeping vs resetting at that one decision by rerunning the same seed. Use stale8 afterward. An early success is credited to both. A pair is informative when exactly one action yields an exhaustive success. Use the existing independent byte oracle. The two depths share seeds and are not independent.

For each source ([poly](select_poly.csv), [square](select_square.csv), [xor](select_xor.csv)) and depth, collect all 36 paired trajectories, seeds 300000+128i. Shuffle branch order with seed i's base seed. Offline acquisition uses 12 pilot pairs then 12 more. Baseline takes the next 12. Selective acquisition ranks the other 24 by (pilot disagreements + 1)/(pilot visits + 2) for the observed state, zero for early termination, stable seed order on ties. No future label enters ranking. Charge selected pairs both full runs plus the prefix of discarded seeds, assuming prefix reuse. Costs are reconstructed evaluation counts, not measured collection time. All pairs were executed for analysis.

| Depth | First 24 informative | Selected informative | First 24 cost | Selected cost incl previews |
|---|---:|---:|---:|---:|
| 2 | 7 | 11 | 812608 | 970624 |
| 3 | 5 | 9 | 804176 | 1022784 |

20/144 vs 12/144. Per million evaluations 10.03 vs 7.42. Sensitivity check after the main comparison: 2000 random subsets after the same pilot (RNG 912, shared seed indices across tasks and depths) averaged 16.0795 informative pairs, range 9–24, mean rate 9.40 per million. This is resampling of a single pool.

## Transfer

[Freeze](https://github.com/danielbenevides-ops/NOEMA/issues/5#issuecomment-7816948340) before testing. Pool source margins by depth and state. Restart for positive reset-minus-keep wins, continue for negative, use stale8 on ties. Test seeds 400000+128i, i=0…23 on cycle 8 objectives excluded from fitting.

| Task | Depth | Keep | Reset | Fixed | First 24 | Selective |
|---|---:|---:|---:|---:|---:|---:|
| [Difference](select_difference.csv) | 2 | 14 | 12 | 13 | 13 | 13 |
| [Product](select_product.csv) | 2 | 20 | 21 | 21 | 21 | 21 |
| [Mixed](select_mixed.csv) | 2 | 14 | 15 | 15 | 15 | 15 |
| Difference | 3 | 13 | 14 | 14 | 14 | 14 |
| Product | 3 | 18 | 20 | 20 | 18 | 20 |
| Mixed | 3 | 12 | 13 | 14 | 14 | 14 |

At depth 3 the flat5 margin flipped from −1 to +1. Twelve actions changed, with wins on 401152 and 401664 and no losses. Depth 2 decisions did not change. Worst deficit vs always keeping was one solve on difference at depth 2. Across 432 source executions, 288 paired test executions and 144 additional live selective runs, all live states, outcomes and costs matched the paired predictions. The two extra solves do not justify replacing fixed stale8. Next vary pilot seeds and compare under equal total evaluation budgets.

## Reproduction

From a disposable checkout. CSV kc and rc count evaluations. Report columns include outcomes, changed actions and selective evaluation count.

```bash
set -eu
tmp=$(mktemp -d)
for t in poly square xor difference product mixed; do
  nice -n 10 python3 -m metacognition.selective "$t" > "$tmp/$t.csv"
  cmp "$tmp/$t.csv" "metacognition/select_$t.csv"
done
python3 -m metacognition.selective report
python3 -c 'from metacognition.selective import sensitivity; sensitivity()'
nice -n 10 python3 -m metacognition.replay_selective
python3 -m unittest metacognition.test_selective
/opt/noema/lean/bin/lean runtime/Budget.lean
```

Three new tests passed on Oracle and 30 locally. Lean 4.12 proved informativePair using propext, Classical.choice and Quot.sound. Binary outcomes differ exactly when one signed difference is one. This does not prove generalization.
