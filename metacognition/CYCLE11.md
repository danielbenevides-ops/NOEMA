# Cycle 11 · Rewarding validation gains per evaluation

**Keep stale8.** The validation archive offered zero improvement over stale8 for any policy choosing a single action per state and depth. The new selector tied round robin on transfer. This experiment cannot establish that the selector learns from positive gains.

## Design

Same cycle 10 training queues and 32 permutations per depth. Each source is tried once. Then choose the highest index: signed cumulative validation gain times 16384 divided by scored genomes spent on that source, plus sqrt(2 log(total pulls)/source pulls). This exploration heuristic has no confidence guarantee. Same 600000 cap per depth, both branches charged. Validation reuses the separate difference/product/mixed archive from cycle 9. Rebuilding it costs 717584 and 718016 evaluations for depths two and three. Validation labels are for fitting only.

For a state with K keep successes and R reset successes, changing binary action a to b changes validation solves by (b−a)(R−K). Lean 4.12 checked validationDelta and validationCeiling with propext and Quot.sound. Each state's score is bounded by max(K,R). Summing the gaps from fixed to those maxima gives zero at both depths. This is a limitation of the observed data and state representation. The mean final validation change was zero at depth two and −0.5625 at depth three. Mean acquisition costs were 590002.5 and 591665 respectively. Historical validation cost is additional.

[64 frozen models](utility.csv) were [registered before testing](https://github.com/danielbenevides-ops/NOEMA/issues/5#issuecomment-7817190187). The three new targets were [x(x+y)](utility_sumprod.csv), [x(x XOR y)](utility_xorprod.csv) and [xy+2x](utility_double.csv). Independent oracle expressions use distributivity and commutativity. Seeds 700000+128i, 24 groups per target, depth 2 or 3, cap 8192. All 288 live branches on Oracle use the cycle 9 paired protocol and exhaustive byte verification. Score each frozen model offline against the same outcomes. Of 144 pairs, 36 terminated early and only 11 had different success flags.

| Source selector | Depth 2 /72 | Depth 3 /72 | Total /144 |
|---|---:|---:|---:|
| Fixed stale8 | 48 | 45 | 93 |
| Random | 47.250 | 45 | 92.250 |
| Round robin | 47.344 | 45 | 92.344 |
| Thompson | 47.438 | 45 | 92.438 |
| Validation gain | 47.344 | 45 | 92.344 |

Worst depth-two score was 45 for all learned selectors. The permutations share evaluation data. No speedup or statistical superiority claim. Next measure validation headroom before fitting and test richer state features, reserving new targets for final evaluation.

## Reproduction

Oracle Linux ARM64, Python 3.14.4, g++ 15.2.0 -O3, nice 10. The first grouped request returned no usable CSVs. Only the three separate subsequent runs are counted. Oracle and local model CSVs matched. Three new Oracle tests and 37 local tests passed. Initial simp alone left two goals open for validationCeiling. Adding omega closed both.

```bash
set -eu
tmp=$(mktemp -d)
python3 -m metacognition.utility fit > "$tmp/utility.csv"
cmp "$tmp/utility.csv" metacognition/utility.csv
for t in sumprod xorprod double; do
  nice -n 10 python3 -m metacognition.utility "$t" > "$tmp/$t.csv"
  cmp "$tmp/$t.csv" "metacognition/utility_$t.csv"
done
python3 -m metacognition.utility report
python3 -m unittest metacognition.test_utility
/opt/noema/lean/bin/lean runtime/Budget.lean
```
