# Temporal interactions · Issue 4

**Decision** Fixed products work for aligned tasks. For shifted tasks,
supervised selection of products works inside the 24-symbol window but
fails beyond it. Keep the explicit register as a recall control. No evidence
of general intelligence or model-level acceleration.

## Protocol and transfer

[Initial design](https://github.com/danielbenevides-ops/NOEMA/issues/4#issuecomment-7817772927).
Use four binary tasks on fair pseudorandom bits. With a=x[t−s], b=x[t−s−1],
c=x[t−d], predict c, a XOR c, a XOR b XOR c, and a ? b : c (mux).
Each seed uses separate training and evaluation segments with 1024 and
1536 scored positions, plus warmup. Shared ridge solver from CLOCK.md,
penalty one, two outputs, earliest maximum. All methods use 96 features.

* Register stores 96 signed bits.
* Reservoir is the always-active delayed three-level model.
* Hybrid keeps its first 32 recurrent features and uses 64 explicit
  features on 16 signed bits. Encoding time includes the original model's
  two bypass copies before replacing those slots.
* Fixed products on 24 signed bits h store h[j], h[0]h[j], h[1]h[j],
  h[0]h[1]h[j] for all j. No target delay is passed to the encoder.

After 24 warmup symbols, seeds 1400–1411 select the fastest representation
within 1 percentage point of the best pooled validation accuracy on d=3,7
per task (at most 30 fewer correct out of 3072). Use median of five shuffled
encoding runs. All 48 selections favored fixed products on this VM.
Seeds 1500–1511 use new weights and streams and refit readouts for d=5,11,19.
All fixed-product scores were 100%. This is transfer of a representation
with known task structure. Median encoding times in microseconds for 1560
states were 50.80, 1882.97, 679.28 and 30.02 in the order above.

**Failure control.** The pilot used s=0. After noting that all required
products were directly available, repeat with s=2 on seeds 1600–1611.
At d=5, fixed XOR fell to 49.99%, hybrid scored 76.66%, reservoir 77.64%.
At d=19 the hybrid only reached 51.27% on plain recall. The first 16 bits
do not cover d=19. The pilot and complete ARM runs matched on original
accuracy counts.

## Learning which inputs to combine

Exploratory follow-up on seeds 1700–1711, shifts 4 and 6, delays 11,19,27.
Use a 32-symbol warmup. For each configuration fit a new shared encoder
on the four training label streams. It receives no shift or delay index.
Enumerate 276 pairs and 2024 triples of positions in the last 24 bits,
using packed XOR and popcount. Rank by maximum absolute signed agreement
over the four tasks, breaking ties by enumeration order. Keep 71 terms,
24 individual bits and a constant. Refit the ridge readouts. No selection
uses evaluation labels. This is supervised retraining per configuration,
not zero-shot delay discovery. Different tasks and shifts reuse sequences
within a seed. Results are correlated.

Held-out mean accuracy (%) pooled over both shifts and 12 seeds. The
hybrid control draws new recurrent weights per configuration.

| Delay | Encoder | Recall | XOR | Parity | Mux |
|---|---|---:|---:|---:|---:|
| 11 | Learned | 100 | 100 | 100 | 100 |
| 11 | Hybrid | 100 | 53.96 | 51.53 | 82.06 |
| 11 | Fixed products | 100 | 50.09 | 49.97 | 75.34 |
| 19 | Learned | 100 | 100 | 100 | 100 |
| 19 | Hybrid | 52.15 | 49.87 | 50.08 | 73.76 |
| 19 | Fixed products | 100 | 50.11 | 50.57 | 75.19 |
| 27 | Learned | 49.87 | 49.85 | 49.38 | 74.80 |
| 27 | Hybrid | 50.32 | 50.19 | 49.90 | 73.76 |
| 27 | Fixed products | 50.53 | 50.18 | 49.92 | 73.41 |

The 96-bit register retained 100% recall at every delay, but its linear
readout stayed near 50% on XOR and parity. Median/max selection time
312.44/374.96 µs, encoding 159.32/214.04 µs per 1536 states. Excludes
readout training and inference. One fit timing per configuration, five
encoding repeats. No production use.

## Why the boundary matters

With sign(x)=1−2x, XOR becomes a product, parity a triple product, and
2 sign(mux) = sign(b)+sign(c)−sign(a)sign(b)+sign(a)sign(c).
The first encoder uses the opposite sign convention, changing coefficients
but preserving the linear span. The learned basis uses sign directly.
At lag 27, two histories can share all 24 visible bits and differ at c.
No deterministic function of that window can distinguish them. For IID
bits, c is independent and uniform given the window. Mux can still reach
75% in expectation by predicting b whenever a is true and guessing otherwise.
Interaction.lean verifies the identities and indistinguishability lemma
without axioms, not the statistical assumptions or learning algorithm.

## Reproduction

In an isolated folder on the Oracle aarch64 guest with Ubuntu GCC 15.2.0,
copy hybrid.cpp, learn.cpp, hybrid_model.hpp, clock_model.hpp, recall.hpp
and Interaction.lean. Single process, shared host, no CPU pinning.

```sh
for name in hybrid learn; do
  g++ -std=c++17 -O3 -ffp-contract=off -Wall -Wextra -Werror "$name.cpp" -o "$name"
  ./"$name" > "$name.csv"
done
/opt/noema/lean/bin/lean Interaction.lean
```

From repository root run python ascension/interaction_summary.py and
OPENBLAS_NUM_THREADS=1 python -m unittest discover -s ascension.
37 tests passed. Local x86_64 and ARM accuracy counts matched. Previous
clock non-timing records and 96 NumPy reference counts also matched.

hybrid.csv rows start with tag and seed. B contains round and four
nanosecond timings. S contains one selected method index per task. A and X
contain delay then four correct counts per encoder in the order above,
with X denoting shifted targets. hybrid_pilot.csv omits X. learn.csv
contains seed, shift, delay, fit ns, five encoding ns, then counts grouped
by learned, register, hybrid and fixed. Task order follows the table.
Next test adaptive window lengths with label noise and delayed feedback,
charging selection and readout costs against a simple explicit register.
