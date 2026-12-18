#!/bin/sh
set -eu
gzip -dc raw.csv.gz >raw.csv
gzip -dc library.csv.gz >library.csv
sha256sum -c hashes.txt
python3 summarize_transfer.py | diff -u results.csv -
lean Transfer.lean
for name in transfer library; do
    g++ -O3 -std=c++20 -Wall -Wextra -Werror "$name.cpp" -o "$name"
    ./"$name" > repeat.csv
    file=raw.csv
    if [ "$name" = library ]; then file=library.csv; fi
    cut -d, -f1-12 "$file" > expected
    cut -d, -f1-12 repeat.csv | diff -q expected -
done
