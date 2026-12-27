#!/bin/bash
# tools/preview.sh [LIST]: takes every picture of LIST (default tests/preview.txt) on this computer and packs them into one zip to hand on. Needs the program to be built; fetches and builds it itself when asked with NEW=1.
set -e; cd "$(dirname "$0")/.."; L=${1:-tests/preview.txt}; O=preview; [ -n "$NEW" ] && { git fetch -q --depth 1 origin "$(git rev-parse --abbrev-ref HEAD)"; git reset -q --keep FETCH_HEAD; }
[ -d build ] || cmake -S . -B build -DCMAKE_BUILD_TYPE=Release > /dev/null; cmake --build build -j "$(getconf _NPROCESSORS_ONLN)"
rm -rf "$O"; mkdir -p "$O"; N=$(git rev-parse --short HEAD); git log -1 --format='%h %s' > "$O/version.txt"; START=$(date +%s)
./build/morningside --shots "$L" "$O" --size 1440 900 --frames 32 2>&1 | tee "$O/log.txt" | grep --line-buffered -E "tris, [0-9]+ draws|error|rror:" || { tail -5 "$O/log.txt"; echo "The run did not finish; the zip still holds what it says."; }
echo "seconds: $(($(date +%s) - START))" >> "$O/version.txt"; rm -f preview-*.zip; zip -q -r "preview-$N.zip" "$O"; echo "Done: $(ls "$O"/*.jpg 2>/dev/null | wc -l | tr -d ' ') pictures in $PWD/preview-$N.zip"; command -v open > /dev/null && open -R "preview-$N.zip" || true
