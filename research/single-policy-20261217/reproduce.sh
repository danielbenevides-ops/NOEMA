#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
root=$PWD
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
cd "$work"
for experiment in pilot replication revision; do
    seed=31000
    rev=0
    if [[ $experiment == pilot ]]; then seed=21000; fi
    if [[ $experiment == revision ]]; then rev=1; fi
    g++ -std=c++17 -Wall -Wextra -Werror -O3 -DFIRST_SEED=$seed -DREVISION=$rev "$root/single.cpp" -o single
    ./single > raw.csv
    python3 "$root/summarize.py" "$seed" > summary.csv
    sha256sum raw.csv
    cmp summary.csv "$root/$experiment.csv"
    mv raw.csv "$experiment.raw.csv"
done
sha256sum -c "$root/SHA256SUMS"
