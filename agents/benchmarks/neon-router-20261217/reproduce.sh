#!/bin/sh
set -eu
export PYTHONDONTWRITEBYTECODE=1
python3 reference.py
python3 router.py
g++ -O3 -Wall -std=c++20 simd.cpp -o simd
g++ -O3 -Wall -std=c++20 router.cpp -o router
lean Arithmetic.lean
lean Router.lean
gzip -dc final.csv.gz > archived.csv
gzip -dc route.csv.gz > archived-route.csv
sha256sum -c hashes.txt
python3 report.py archived.csv | diff -u report.csv -
python3 route_report.py archived-route.csv | diff -u route_report.csv -
./simd 9300 96 5 > rerun.csv
./router > rerun-route.csv
python3 report.py rerun.csv > rerun-report.csv
python3 route_report.py rerun-route.csv > rerun-route-report.csv
# Compare every result except duration.
cut -d, -f1-6 archived.csv > expected
cut -d, -f1-6 rerun.csv | diff -q expected -
cut -d, -f1-5,7- archived-route.csv > expected
cut -d, -f1-5,7- rerun-route.csv | diff -q expected -
echo 'Reproduced all non-timing results.'
