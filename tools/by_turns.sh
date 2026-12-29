#!/bin/bash
# What a change of the shaders costs: the same view with the old and the new ones by turns, in one run. Two runs cannot be compared: the same program came out 17 per cent apart (28 December), and other cars drive through the view.
#   git show main:shaders/light.frag > /tmp/old/light.frag      (into a folder of its own all files that are to be the old ones; the others come from shaders/)
#   [TIER=1] [TURNS=5] [PICTURES=10] tools/by_turns.sh /tmp/old "at:1010-1500:wet -20 -95 1.7 60 -6 62" [morningside's options, --cooked DIR ...]
# Prints each turn, then the mean of the best and of the median pictures of both, and how far single turns lie apart: what is smaller than that is not seen. A few places changed in C++ alone cannot be measured this way
cd "$(dirname "$0")/.." || exit 1; [ $# -ge 2 ] || { sed -n 2,6p "$0"; exit 1; }; OLD=$1; VIEW=$2; shift 2; T=$(mktemp -d); trap 'rm -rf "$T"' EXIT; mkdir "$T/new" "$T/out"
{ echo "view $VIEW"; for _ in $(seq "${TURNS:-5}"); do printf 'shaders %s\nms %s\nshaders %s\nms %s\n' "$T/new" "${PICTURES:-10}" "$OLD" "${PICTURES:-10}"; done; } > "$T/list.txt"
build/morningside --tier "${TIER:-1}" --tex 256 --size 640 360 --frames 4 "$@" --shots "$T/list.txt" "$T/out" 2>&1 | grep --line-buffered '^shaders from\|^ms: ' | awk -v new="$T/new" '
  /^shaders from/ { w = $3 == new ? "new" : "old"; next } { print w, $0; m[w] += $3; b[w] += $5; n[w]++; if (!(w in lo) || $5 + 0 < lo[w]) lo[w] = $5 + 0; if ($5 + 0 > hi[w]) hi[w] = $5 + 0 }
  END { for (w in n) printf "%s: best %.1f, median %.1f ms on average of %d turns; best ones from %.1f to %.1f\n", w, b[w] / n[w], m[w] / n[w], n[w], lo[w], hi[w]; if (n["new"] && n["old"]) printf "new to old: best %.3f, median %.3f\n", b["new"] / n["new"] * n["old"] / b["old"], m["new"] / n["new"] * n["old"] / m["old"] }'
