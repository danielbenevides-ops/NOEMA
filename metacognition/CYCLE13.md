# Cycle 13 · Generating avoidable failures

**Retain stale8.** Adaptive collection found one correctable error vs two for cyclic collection. Both learned the same decisions. All 24 changes on reserved tests preserved the original success flag.

## Acquisition

Run a fresh paired Genesis search at every draw. For each task use seed 900000+128i for its ith pair, starting at zero. Continue for three batches of eight generations, then compare keep against reset, followed by stale8. Each branch has an 8192 evaluation cap and uses the exhaustive byte verifier. Reserve 16384 before sampling under a 650000 cap per method. Thompson sampling (RNG 1301) starts each task at Beta(1,1). Reward one only when stale8 fails and the alternative solves. Increment the success or failure parameter after each pair. Cyclic chooses the least sampled task, ties in source order.

| Method | minus | bitadd | curve | Correctable errors | Evaluations |
|---|---:|---:|---:|---:|---:|
| [Adaptive](challenge_adaptive.csv) | 25 | 13 | 12 | 1 | 635664 |
| [Cyclic](challenge_cyclic.csv) | 19 | 18 | 18 | 2 | 649392 |

The first minus seed yielded a correction. The adaptive run never reached curve seed 901664 where cyclic found another. One run per selector cannot establish a population-level difference. Training counts only correctable failures for source selection but uses all signed reset-minus-keep margins for fitting. [Frozen rules](https://github.com/danielbenevides-ops/NOEMA/issues/5#issuecomment-7817568569) both keep in flat5 and gain5 and default to stale8 for ties. Only flat5 differs from fixed.

## Reserved evaluation

24 seeds per task starting at 1000000, stride 128. Each objective has two live branches per seed. After paired scoring the frozen adaptive policy ran separately and reproduced all 72 states, exact outcomes and costs.

| Task | Keep | Reset | Fixed | Cyclic | Adaptive | Changed vs fixed |
|---|---:|---:|---:|---:|---:|---:|
| [xy−y](challenge_less.csv) | 23 | 23 | 23 | 23 | 23 | 10 |
| [(x+y) XOR y](challenge_toggle.csv) | 16 | 18 | 18 | 18 | 18 | 0 |
| [x²+xy+y](challenge_cross.csv) | 6 | 6 | 6 | 6 | 6 | 14 |

These new expressions are related to prior byte tasks. Independent verifier forms use distributivity and commutativity. Only toggle seeds 1000256 and 1000768 had discordant outcomes, both favoring reset in flat6. Fixed already reached the hindsight ceiling of 47/72. Learned policies cost 370656 test evaluations vs 370480 fixed before training. No generalization gain. Next vary intervention time on separate development seeds and retain an unbiased test panel.

## Reproduction

Oracle ARM64 Linux, g++ 15.2.0 -O3, Python 3.14.4, nice 10. 210 training branches, 144 reserved branches, 72 live replays. Three Oracle tests and 42 local tests passed. Lean 4.12 verified avoidableFailure with propext, Classical.choice and Quot.sound. The theorem characterizes strict improvement of a binary outcome, not the sampling policy.

```bash
set -eu
tmp=$(mktemp -d)
for t in adaptive cyclic less toggle cross; do
  nice -n 10 python3 -m metacognition.challenge "$t" > "$tmp/$t.csv"
  cmp "$tmp/$t.csv" "metacognition/challenge_$t.csv"
done
python3 -m metacognition.challenge fit
python3 -m metacognition.challenge report
nice -n 10 python3 -m metacognition.replay_challenge
python3 -m unittest metacognition.test_challenge
/opt/noema/lean/bin/lean runtime/Budget.lean
```
