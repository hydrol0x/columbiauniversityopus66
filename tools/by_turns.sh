#!/bin/bash
# What a change of the shaders costs: the same view with the old and the new ones by turns, in one run. Two runs cannot be compared: the same program came out 17 per cent apart (28 December).
# Shadow maps are drawn anew by turns, so pictures differ among themselves: only the mean over 16 or more counts
#   git show main:shaders/light.frag > /tmp/old/light.frag      (into a folder of its own all files that are to be the old ones; the others come from shaders/)
#   [TIER=1] [TURNS=5] [PICTURES=16] tools/by_turns.sh /tmp/old "at:1010-1500:wet -20 -95 1.7 60 -6 62" [morningside's options, --cooked DIR ...]
# Prints each turn, the means of both and how far single turns lie apart: what is much smaller than that is not seen. A file in the folder that no program of the view reads is named. A few places changed in C++ alone cannot be measured this way
cd "$(dirname "$0")/.." || exit 1; [ $# -ge 2 ] || { sed -n 2,6p "$0"; exit 1; }; OLD=$1; VIEW=$2; shift 2; T=$(mktemp -d); trap 'rm -rf "$T"' EXIT; mkdir "$T/new" "$T/out"
{ echo "view $VIEW"; for _ in $(seq "${TURNS:-5}"); do printf 'shaders %s\nms %s\nshaders %s\nms %s\n' "$T/new" "${PICTURES:-16}" "$OLD" "${PICTURES:-16}"; done; } > "$T/list.txt"
build/morningside --tier "${TIER:-1}" --tex 256 --size 640 360 --frames 4 "$@" --shots "$T/list.txt" "$T/out" 2>&1 | grep --line-buffered '^shaders from\|^ms: \|^NOT MEASURED' | awk -v new="$T/new" '
  /^NOT MEASURED/ { bad[$0] = 1; next } /^shaders from/ { w = $3 == new ? "new" : "old"; next } { print w, $0; v = $3 + 0; m[w] += v; n[w]++; if (!(w in lo) || v < lo[w]) lo[w] = v; if (v > hi[w]) hi[w] = v; d[w] += $10 }
  END { for (w in n) printf "%s: mean %.1f ms over %d turns, single turns from %.1f to %.1f; %d draws\n", w, m[w] / n[w], n[w], lo[w], hi[w], d[w] / n[w]; if (n["new"] && n["old"]) printf "new to old: %.3f\n", m["new"] / n["new"] * n["old"] / m["old"]; for (b in bad) print b }'
