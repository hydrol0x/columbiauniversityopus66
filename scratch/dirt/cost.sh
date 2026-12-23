#!/bin/bash
# cost.sh W H: GPU time per pass, with and without the silt, turn about
export VGL_READBACK=none QUICK=48
for i in 1 2 3; do echo "ON $i"; xvfb-run -a ./build/morningside --bench --size $1 $2 2>&1 | grep -E "^GPU ms|\| [0-9.]+ [0-9.]+$|error"; echo "OFF $i"; NOSILT=1 xvfb-run -a ./build/morningside --bench --size $1 $2 2>&1 | grep -E "^GPU ms|\| [0-9.]+ [0-9.]+$|error"; done
