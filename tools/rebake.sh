#!/bin/bash
# All baked light in one go, after buildings or ground have changed: the light thrown back at any hour, that of the film, the open sky over the ground; then packed. Run from anywhere, with the program built.
# Every file is written beside the old one and takes its place when it is whole. tools/rebake.sh [open|gi|basis|light ...]: only these steps.
set -e; cd "$(dirname "$0")/.."; [ $# = 0 ] && set -- light; T=$SECONDS
for k in "$@"; do t=$SECONDS; NOOPEN=1 $(command -v xvfb-run >/dev/null && echo xvfb-run -a) ./build/morningside --bake $k 2>&1 | grep -E "bake|gi[01]|suns|sky|bounce|kept|cranni|world built|not |rror" ; [ ${PIPESTATUS[0]} = 0 ] || { echo "--bake $k failed: the light is as it was, or partly new; run it again"; exit 1; }; echo "== $k: $((SECONDS - t)) s"; done
python3 tools/pack_light.py; echo "== all: $((SECONDS - T)) s, $(du -cm assets/light/*.pak | tail -1 | cut -f1) MB"
