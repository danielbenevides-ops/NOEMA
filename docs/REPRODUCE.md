# Reproduction

From repository root, use Python 3, g++ and Lean 4.12. Run in a disposable checkout.

```sh
python3 language/noema_lang.py
python3 language/compiler.py
g++ -O3 genesis/genesis.cpp -o /tmp/noema-genesis
/tmp/noema-genesis
g++ -O3 evolution/micro.cpp -o /tmp/noema-micro
/tmp/noema-micro
lean formal/Genesis.lean
lean formal/Factor.lean
lean formal/Meta.lean
lean formal/Persistent.lean
```
Language.lean is a known failed proof draft. Ascension scripts contain VM-specific model/library paths and need porting; gguf.py generates tensor metadata. No weights included. Generated demos, binaries and CIR outputs are not archived; language scripts regenerate them. Benchmark results in STATUS are historical reports, not CI results. Original production VM service sources have not been archived. Do not execute unreviewed evolved code outside a bounded interpreter.