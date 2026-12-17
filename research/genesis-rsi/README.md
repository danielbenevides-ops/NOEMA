# Genesis RSI research archive

Experimental research into cumulative symbolic program discovery and bounded evolution of mutation operators. All mathematical outputs are modulo 256.

## Findings
- Cycle 021: manually supplied macros improve some tasks substantially but harm 3x+y. Earlier cycles have a weight-reset confound.
- Cycle 023: reuse of evolved programs increased successes from 208 to 686 across 1024 attempts per arm.
- Cycle 024: recursive archive achieved 493/512 successes versus 11/512 without archive. Acquisition cost excluded.
- Cycles 025–028: parameter and bounded mutation bytecode evolution; inconsistent generalization.
- Cycle 029: original 376/384 successes versus evolved 368/384, with higher work for evolved operator on every task.
- Cycle 030: two operator changes passed small independent validation batches.
- Cycle 031: expanded paired-seed validation, 14 tasks, 64 seeds per arm, three arms. Final aggregate (operator, successes, interpreted instruction count): [('', 889, 23793840128), ('%', 883, 25663976198), ('(%', 890, 24205847298)]

## Reproduction and caveats
Source snapshots are in genesis/, reproduce/, and cycle directories. Raw JSONL records for cycles 025–031 are archived where available. Cycle 031 is split into six consecutive seven-record files. Some earlier raw logs and orchestration scripts remain on the VM and are not yet archived. Archive files are version-dependent. The interpreter counts work, not wall time. Signed overflow in some older target expressions and seed-dependent fitness weight in pre-021 experiments limit interpretation. Validation tasks have been used in earlier research; they are not fully novel. No sustained exponential intelligence growth or unrestricted self-rewriting has been demonstrated. Do not equate task-specific efficiency with general intelligence.
