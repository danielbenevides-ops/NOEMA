# Cycle 10 · Learning where to collect experience

## Design

Thompson sampling chooses which source task to query next. Each task starts with a Beta(1,1) prior. Draw a sample per available task, choose the largest, then add one success for differing paired outcomes or one failure for a tie. The learner observes no future labels before committing. This estimates disagreement probability, which may differ from downstream value. Uniform random and round robin use identical shuffled queues.

Replay the 36 paired cycle 9 training rows per source and depth, without replacement per run. Shuffle seeds 6100+i and policy RNG 7100+i for i=0…31. Reserve 16,384 scored genomes before accessing a pair and charge both branches including initialization. Each method has 600,000 evaluations per depth. Unspent balances vary because of early stops. These are simulated acquisition costs against an existing archive. The 32 permutations reuse observations. They are not independent new training sets.

[Oracle training archive](acquisition.csv) was [frozen before testing](https://github.com/danielbenevides-ops/NOEMA/issues/5#issuecomment-7817067557). Positive restart-minus-keep margin by state selects reset, negative selects keep, zero follows stale8. Keep earlier batches uninterrupted. After the intervention all branches follow stale8. Test each action live once per seed, objective and depth, then score all frozen policies on those outcomes. Each trial uses at most 8,192 scored genomes. Success requires exhaustive verification on all 65,536 byte pairs.

| Depth | Source selector | Mean charged | Mean informative pairs |
|---|---|---:|---:|
| 2 | Random | 592192.5 | 6.438 |
| 2 | Round robin | 590002.5 | 6.344 |
| 2 | Thompson | 590480.5 | 6.313 |
| 3 | Random | 590007 | 5.906 |
| 3 | Round robin | 592309 | 5.844 |
| 3 | Thompson | 590275.5 | 5.219 |

At depth two Thompson allocated 21.44 pairs on average to the polynomial vs 12.66 to square and 16.03 to XOR. It learned a preference but collected fewer disagreements than random at both depths.

## Primary transfer test

[Quadratic](novel_quadratic.csv) x²+y, [carry](novel_carry.csv) (x+y) XOR x and [factor](novel_factor.csv) xy+y. Seeds 500000+128i for i=0…23. All methods including fixed scored 144/144. Of these 97 terminated before the requested intervention, and only two branch pairs differed. The ceiling prevents a meaningful superiority claim.

## Exploratory stress test

[Declared separately](https://github.com/danielbenevides-ops/NOEMA/issues/5#issuecomment-7817082423) after observing saturation, without changing models. Use [shift](novel_shift.csv) xy+x−y, [blend](novel_blend.csv) (x+y)(x XOR y), [norm](novel_norm.csv) x²+y², seeds 600000+128i. Three early stops and only 11 discordant pairs among 144. Independent oracle identities follow commutativity, xy+x−y=(x−1)y+x and x²+y²=(x+y)²−2xy.

| Method | Mean solves depth 2 /72 | Depth 3 /72 | Total /144 |
|---|---:|---:|---:|
| stale8 | 10 | 11 | 21 |
| Random | 10.250 | 10.250 | 20.500 |
| Round robin | 10.219 | 10.156 | 20.375 |
| Thompson | 10.188 | 10.156 | 20.344 |

Thompson ranged from 10 to 11 solves at depth two and 8 to 11 at depth three. Retain fixed control. A disagreement can repeat familiar information or contradict the transfer objective. Next compare choosing experiences by improvement on a separate validation set per evaluation. No promotion.

## Reproduction

Oracle ARM64, Linux, Python 3.14.4, g++ 15.2.0 -O3, nice 10. The six objectives used 576 live Genesis branch runs. Oracle and local acquisition CSVs matched byte for byte. Four new tests passed on Oracle and 34 locally. Lean 4.12 checked pairReservation using propext and Quot.sound. The bound assumes each branch obeys its own cap.

```bash
set -eu
tmp=$(mktemp -d)
python3 -m metacognition.acquire fit > "$tmp/acquisition.csv"
cmp "$tmp/acquisition.csv" metacognition/acquisition.csv
for t in quadratic carry factor shift blend norm; do
  nice -n 10 python3 -m metacognition.acquire "$t" > "$tmp/$t.csv"
  cmp "$tmp/$t.csv" "metacognition/novel_$t.csv"
done
python3 -m metacognition.acquire report
python3 -m metacognition.acquire stress
python3 -m unittest metacognition.test_acquire
/opt/noema/lean/bin/lean runtime/Budget.lean
```
