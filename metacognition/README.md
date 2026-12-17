# Front 5 · Does feedback improve a fixed allocation budget?

Hypothesis: UCB1 can use feedback to outperform a calibrated fixed arm when the best arm changes. A stationary control measures the price of exploration. No scheduler or runtime implementation existed at base 65be2e9. This experiment runs trusted Python policies only.

## Reproduce

From the repository root on Linux x86_64, AMD EPYC 9V74, single process, CPython 3.12.16, standard library only. Code and [raw per-trial CSV](results.csv) at commit 399d9a4.

```sh
python3 -m unittest discover -v
python3 -m metacognition.benchmark > /tmp/noema-schedule.csv
cmp metacognition/results.csv /tmp/noema-schedule.csv
sha256sum /tmp/noema-schedule.csv
```

Five tests passed and a separate replay matched. SHA-256 was `fa1f0456e445afd0c9b6638199489f8de3d573a626bcfab7205fed720a4fda86`. CSV rows give scenario, seed, policy, total hits, then space-separated pull and hit counts ordered by arm 0–3. The seed reconstructs all potential outcomes.

## Design

Each trial has 512 unit-cost decisions. For each seed, Python Random generates one integer in [0,99] per time and arm, in row order. A hit occurs below the arm's percentage. Stable uses (20,40,60,80), flat uses (50,50,50,50), and switch reverses stable rates at step 256 (zero-based). All policies see the same potential outcomes for each seed. Scenarios share random draws, so do not pool them as independent trials.

- Fixed chooses the highest total over full information on seeds 0–15 separately per scenario (arms 3, 1, 0 respectively). This gives it prior data at no test cost.
- Uniform cycles through arms. Commit cycles for 64 steps then repeats the empirical winner.
- UCB1 samples each arm once then maximizes $s_i/n_i + \sqrt{2\ln(t)/n_i}$ with $t$ completed steps, $s_i$ hits and $n_i$ pulls. Ties favor the lowest index. Policies receive only the step and immutable counts.

No equivalence rewrite is involved. For a completed run, initially all counts vanish. At each step exactly one pull count increases by one and its hit count increases by zero or one. Induction gives $\sum_i n_i=t$ and $0\le s_i\le n_i$, hence exactly 512 pulls and at most 512 hits. For any constant arm under reversal the expected total is $256p+256(1-p)=256$. The stable best arm expects $512(0.8)=409.6$.

## Held-out results

Seeds 1000–1063, 768 policy trials. Entries are mean hits with minimum in parentheses. Wins and worst paired difference compare UCB1 with fixed on the same seed.

| Scenario | Fixed | Uniform | Commit | UCB1 | Wins | Worst difference |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Stable | 409.91 (391) | 255.91 (236) | 377.38 (209) | 364.59 (346) | 0/64 | −55 |
| Flat | 255.30 (229) | 256.72 (226) | 255.81 (236) | 255.56 (226) | 35/64 | −38 |
| Switch | 255.94 (238) | 255.02 (233) | 237.52 (212) | 355.77 (330) | 64/64 | +75 |

Feedback helped on this particular reversal. UCB1 lost to fixed on every stable seed and beat commit on only 8 stable seeds. Commit performed especially poorly after reversal because it could no longer change arms. Flat gives no convincing advantage. Keep fixed as a control.

These are simulated hits. No programs were proposed, evaluated or accepted. The loop bounds calls only and cannot contain untrusted callbacks. Timing, offline training cost, real worker isolation, model quality and system throughput remain unmeasured. No evaluator or rollback changes.

Next hypothesis: a sliding window improves adaptation to randomly timed changes. Compare against these controls on new seeds with unequal action costs, score per unit spent and report stationary losses.
