#!/bin/bash
set -eu
umask 077
export PYTHONDONTWRITEBYTECODE=1
test -f ../lab41/round.j4CopB/lab41/transfer.csv
test -f ../lab42/scale40.so
test -f ../scale40/best
for test in */test*.py; do python3 -B "$test"; done
python3 -B confidence/run.py --test
for f in create blind finalset; do python3 -B "$f.py"; done
bash suite.sh
for f in plastic blend cycles; do python3 -B "$f.py" > "$f.json"; done
python3 -B live.py > live.jsonl
/opt/noema/lean/bin/lean Guard.lean
