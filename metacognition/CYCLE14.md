# Cycle 14 · When should the first population restart?

**Decision:** keep stale8. The pooled learner selected no overrides. The XOR specialist learned to intervene at generation 4 and solved two more requests overall, but lost one net solve on squared difference. A fixed early restart at generation 2 scored highest on this panel. No evidence yet that learned timing consistently beats the fixed alternatives.

## Oracle protocol

Linux ARM64, g++ 15.2.0 -O3, Python 3.14.4, nice 10, disposable workspace. Each run charges 128 initial evaluations per population and 112 per generation under cap 3712. Stop at training score 512 and verify all byte pairs before credit. Checkpoints 2, 4 and 8 are cumulative. Key = generation, strict gain since initialization, current score divided by 64 rounded down. Only scores available at the checkpoint are used. After reset or after passing generation 8, resume stale8 (restart after a flat eight-generation batch if affordable). All controls use identical split observations. No timing speedup claim.

For each source ([poly](stop_poly.csv), [square](stop_square.csv), [xor](stop_xor.csv)), run 24 seeds 1100000+128i, i=0…23. Shuffle jobs with RNG seeded by request seed. CSV policy 0 is stale8, -1 keeps through generation 8, 2/4/8 force the first reset if still unsolved. First indicates the first reset generation or zero if none. A dash means the checkpoint was not reached before termination or reset.

Work backward from generation 8, comparing each forced outcome against the fitted continuation on paired seeds per key. At 8 compare the opposite of stale8 against it. Override only on strict net gains. No optimality guarantee under state aggregation. The [frozen pooled model](https://github.com/danielbenevides-ops/NOEMA/issues/5#issuecomment-7817726459) was empty. [Exploratory specialists](https://github.com/danielbenevides-ops/NOEMA/issues/5#issuecomment-7817731961) were declared before test. Square learned to reset on improved bucket 5 at 2 or 8. XOR learned to reset in bucket 5 at 4 regardless of improvement. Poly reproduced stale8.

## Results on separate objectives and seeds

24 requests per target, seeds 1200000+128i. These tasks appeared in earlier cycles but were excluded from this fit. Each cell is the number of exact successes.

| First intervention | [Difference](stop_difference.csv) | [Product](stop_product.csv) | [Mixed](stop_mixed.csv) | Total | Scored genomes | Wins / losses vs stale8 |
|---|---:|---:|---:|---:|---:|---:|
| stale8 | 6 | 13 | 10 | 29 | 202432 | 0 / 0 |
| Pooled learner | 6 | 13 | 10 | 29 | 202432 | 0 / 0 |
| Keep at 8 | 8 | 14 | 9 | 31 | 200144 | 5 / 3 |
| Reset at 2 | 4 | 16 | 12 | 32 | 211312 | 12 / 9 |
| Reset at 4 | 4 | 16 | 11 | 31 | 206608 | 9 / 7 |
| Reset at 8 | 6 | 13 | 10 | 29 | 202352 | 5 / 5 |
| Square specialist | 5 | 14 | 10 | 29 | 203616 | 3 / 3 |
| XOR specialist | 5 | 16 | 10 | 31 | 203568 | 6 / 4 |

The square and XOR specialists made 9 and 23 early resets respectively. The fixed generation-2 control lost two net successes on difference and spent 8880 extra evaluations overall. Different targets favor different choices. Next compare a source selector using only early prefix information with fixed timings on another untouched panel.

## Reproduction

360 training runs, 432 primary test runs and 144 separate live specialist runs. All specialist successes, costs and first reset times matched the paired replay. Four Oracle unit tests and 46 local tests passed. Lean 4.12 verified earlyRestartFits using propext and Quot.sound: initial population, up to eight generations, a restart and another full batch fit inside 3712. It does not prove decision quality.

```bash
set -eu
tmp=$(mktemp -d)
for t in poly square xor; do
  nice -n 10 python3 -m metacognition.timing_policy "$t" > "$tmp/$t.csv"
  cmp "$tmp/$t.csv" "metacognition/stop_$t.csv"
done
python3 -m metacognition.timing_policy fit > "$tmp/rule"
for t in difference product mixed; do
  nice -n 10 python3 -m metacognition.timing_policy "$t" < "$tmp/rule" > "$tmp/$t.csv"
  cmp "$tmp/$t.csv" "metacognition/stop_$t.csv"
done
python3 -m metacognition.timing_policy report
python3 -m metacognition.timing_summary
nice -n 10 python3 -m metacognition.verify_timing
python3 -m unittest metacognition.test_timing_policy
/opt/noema/lean/bin/lean runtime/Budget.lean
```
