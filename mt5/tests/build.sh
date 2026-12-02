#!/usr/bin/env bash
# Mechanically convert E3B_Core.mqh to C++ and build the harness (needs a C++17 compiler, e.g. `python -m ziglang c++`).
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
CXX="${CXX:-c++}"
OUT="${1:-$HERE/build}"
mkdir -p "$OUT"
perl -pe '
  s/\b(const\s+)?(double|int|long)\s*&\s*(\w+)\s*\[\]/${1}DArr<$2> &$3/g;
  s/^(\s*)(double|int|long|E3Sig|E3Box|MqlRates)\s+(\w+)\[\];/$1DArr<$2> $3;/;
  s/^(\s*)(string)\s+(\w+)\[\];/$1DArr<$2> $3;/;
' "$HERE/../E3B_Core.mqh" > "$OUT/E3B_Core_cpp.h"
cp "$HERE/mql_shim.h" "$HERE/harness.cpp" "$OUT/"
$CXX -std=c++17 -O1 -Wall -Wno-unused-function -Wno-sign-compare -I"$OUT" "$OUT/harness.cpp" -o "$OUT/harness"
echo "built $OUT/harness"
