#!/bin/sh
# The page's reader and the engine's say the same of a head: tests/ownhead/say.sh [FILE.head ...]      without a file: sample.head and strands.head (hair as strands), made of numbers, nobody's. ENGINE=build/morningside asks the finished program instead of its reader alone
set -e; cd "$(dirname "$0")/../.."; M=assets/ownhead/shared/face.bin; T=$(mktemp -d); trap 'rm -r "$T"' EXIT; [ $# -gt 0 ] || set -- tests/ownhead/sample.head tests/ownhead/strands.head
echo "5036fb6e46d5548616df94a646661e7fa16390faeab786803de00fc4670dabce  $M" | sha256sum -c --status || { echo "$M is not the mean head that players' heads count from" >&2; exit 1; }
[ -n "$ENGINE" ] || ${CXX:-g++} -std=c++17 -O2 -DHEADSAY -Isrc -Ithird_party src/headsay.cpp src/headmath.cpp src/headgrow.cpp src/headlite.cpp src/blocks4.cpp src/stb.cpp -o "$T/say"
for f; do node web/ownhead/test/say.mjs "$f" > "$T/page"; if [ -n "$ENGINE" ]; then HEADTEST=1 "$ENGINE" "$f" > "$T/engine"; else "$T/say" "$f" "$M" > "$T/engine"; fi; diff "$T/page" "$T/engine" && echo "$f: both say the same, $(wc -l < "$T/page") lines"; done
