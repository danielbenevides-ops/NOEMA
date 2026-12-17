#!/usr/bin/env bash
# Run in a disposable checkout on each native Linux host.
set -euo pipefail
cd "$(dirname "$0")/.."
arch=$(uname -m)
case "$arch" in
  x86_64|aarch64) ;;
  *) echo "Unsupported architecture: $arch" >&2; exit 1 ;;
esac
test "$(uname -s)" = Linux
test "$(g++ -dumpmachine | cut -d- -f1)" = "$arch"
echo '575bc1d53e1d54c4d9f024e65185cfdacd0ba27bd0c135606934f55455277a50  genesis/genesis.cpp' | sha256sum -c -
out=$(mktemp -d "./genesis-${arch}.XXXXXXXX")
echo "Results directory: $out"
{
  uname -smr
  grep -m1 -E '^(model name|CPU part|Processor)' /proc/cpuinfo || echo 'CPU model unavailable'
  g++ -dumpmachine
  g++ --version
  python3 --version
} > "$out/host.txt"
python3 -m unittest reproduce.test_genesis
python3 reproduce/genesis.py > "$out/replay.jsonl"
python3 - "$out/replay.jsonl" "$arch" <<'PY'
import sys
from reproduce.compare import read
from statistics import median

compiler, scores, times = read(*sys.argv[1:])
print(compiler, scores)
for variant, values in times.items():
    print(f"{variant}: median {median(values)*1000:.3f} ms, worst {max(values)*1000:.3f} ms")
PY
