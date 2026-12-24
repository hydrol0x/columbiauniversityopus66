#!/bin/bash
# All baked light in one go, after buildings, ground or trees' trunks have changed: open sky over the ground, the film's light, the parts for any hour; then packed. Run from the root of the tree, with the program built.
# Needs about 12 GB of memory; says how long each step took and how large the files are. tools/rebake.sh [open|gi|basis ...]: only these steps.
set -e; cd "$(dirname "$0")/.."; [ $# = 0 ] && set -- open gi basis; T=$SECONDS
for k in "$@"; do t=$SECONDS; NOOPEN=1 $(command -v xvfb-run >/dev/null && echo xvfb-run -a) ./build/morningside --bake $k 2>&1 | grep -vE "^static|^texture" ; [ ${PIPESTATUS[0]} = 0 ] || { echo "--bake $k failed"; exit 1; }; echo "== $k: $((SECONDS - t)) s"; done
python3 tools/pack_light.py; echo "== all: $((SECONDS - T)) s, $(du -cm assets/light/*.pak | tail -1 | cut -f1) MB"
