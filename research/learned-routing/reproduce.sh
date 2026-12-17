#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
src=$PWD
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
cd "$work"
g++ -std=c++17 -O3 -Wall -Wextra -Werror "$src/gate.cpp" -o gate
./gate > raw.csv
echo '7fefe9789bd1581fc6752b2eec0c1d479ec6c54cfe114c7910a0900a631c9f30  raw.csv' | sha256sum -c -
python3 "$src/summarize.py" > summary.csv
cmp routing.txt "$src/routing.txt"
cmp summary.csv "$src/summary.csv"
echo "Verified routing table and paired summaries."
