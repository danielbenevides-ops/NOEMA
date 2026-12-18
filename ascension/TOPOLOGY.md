# Issue 4 · Does octahedral recurrence improve held-out accuracy?

**Decision** Keep K₂,₂,₂ experimental. The primary hypothesis was higher
mean next-byte and delayed-recall accuracy than both matched controls.
Next-byte accuracy fell against both. The short memory test saturated.

## Reproduce

Run at this revision from the repository root. Same environment and text
inputs as [cycle 1](EXPERIMENT-4.md), AMD EPYC 9V74 guest, Python 3.12.16,
NumPy 2.3.5, SciPy 1.17.0, OpenBLAS 0.3.30.

```sh
export OPENBLAS_NUM_THREADS=1
python -m unittest discover -s ascension -p 'test_*.py'
python ascension/topology.py > /tmp/topology.jsonl
python ascension/topology.py --summary < /tmp/topology.jsonl
cmp /tmp/topology.jsonl ascension/topology.jsonl
```

Eight tests passed. A full repeat produced byte-identical JSONL locally.
Other BLAS implementations can change near ties. Each line stores held-out
counts for one seed. Repeating the first experiment's reservoir after the
shared encoder refactor reproduced 260, 272 and 262 correct predictions.

## Matched design

A simple undirected 4-regular graph on six vertices has a 1-regular
complement, necessarily three disjoint pairs. Removing these pairs from
the complete graph gives K₂,₂,₂ up to relabeling. Randomizing labels alone
would duplicate the topology. We therefore compare the following masks.

- **Octa** connects each of six groups of 16 units to all groups outside
  its pair. There are 6 × 4 / 2 = 12 undirected group edges. Opposite
  directions use separate weights.
- **Cycle** removes self connections and a directed six-cycle from the
  complete directed block matrix. This changes reciprocity.
- **Shuffle** permutes only the input columns of the octahedral mask,
  breaking alignment of source and destination groups. Self links are possible.
- **Dense** uses all 9,216 recurrent coefficients as an extra reference.

Each sparse mask has 64 inputs and outputs per unit, hence 96 × 64 = 6,144
recurrent coefficients. A column permutation preserves every row count and
permutes equal column counts. All implementations execute dense multiplication
including zeros. No runtime savings inferred.

For each paired seed 100–119 use shared Gaussian weights before masking,
row L2 norm 0.8 after masking, identical embeddings and the same sequences.
No spectral-radius matching. The recurrent weights stay frozen.
Reuse cycle 1's tanh recurrence and fit only a ridge readout with penalty 1.
At each step score after consuming the current symbol. Reset state between
train and test. Train on README.md and predict the next ROADMAP.md byte
(937 targets, one shared test document). In recall use independent uniform
four-symbol sequences of length 2048 for train and test. Predict the symbol
d steps back after discarding the first d outputs. Chance accuracy is 25%.

## Results

Mean held-out top-1 accuracy (%) over seeds. The last column is the lowest
octahedral accuracy among the 20 runs.

| Task | Octa | Cycle | Shuffle | Dense | Octa worst |
|---|---:|---:|---:|---:|---:|
| Next byte | 26.9530 | 27.7001 | 27.2999 | 26.9744 | 25.5069 |
| Recall 3 | 99.9927 | 99.9902 | 99.9902 | 99.9927 | 99.9022 |
| Recall 5 | 63.3186 | 62.6774 | 63.8375 | 62.7533 | 57.2198 |
| Recall 7 | 29.3459 | 28.7702 | 29.2063 | 28.7065 | 26.4576 |

Octa lost 14/20 byte comparisons against each matched control. Recall 3
tied 17/20 times against each. We added delays 5 and 7 after observing
this ceiling, reusing the same sequences. These are exploratory results.
At delay 5 the worst paired deficit against shuffle was 8.0764 percentage
points. At delay 7 Octa led shuffle by 0.1396 points on average with
10 wins, one tie and nine losses. No reliable advantage established.

The 320 readout fits (20 seeds × 4 tasks × 4 masks) are diagnostic runs.
No evolutionary proposals or accepted mutations. These results concern a
small reservoir, with no Qwen evaluation or claim of equivalent behavior.
Next test whether matching spectral radius changes the lag-7 result on
fresh seeds and independent data before choosing a topology.
