#!/bin/bash
# go.sh [views...]: build, then render the named views (V1 V5 ...) into c/
S=/tmp/claude-0/s/948675706019/scratchpad; . $S/env.sh; export POSES=$PWD/poses_mine.json
[ -n "$CM" ] && $S/slot cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Release -DCMAKE_CXX_COMPILER_LAUNCHER=ccache > /dev/null
o=$($S/slot ninja -C build 2>&1); echo "$o" | grep -E "error|FAILED" | head -20; echo "$o" | grep -q "Linking\|no work" || { echo "$o" | tail -5; exit 1; }
a=(); for v in "$@"; do case $v in V*|P*) a+=("$(grep "crop,$v," $S/hav2/views.txt)");; *) a+=("$v");; esac; done
[ ${#a[@]} -gt 0 ] && $S/slot python3 $S/hav2/crops.py $S/hav2/c "${a[@]}" 2>&1 | grep -v "^$" | grep -v "\[pod\]" | tail -6
