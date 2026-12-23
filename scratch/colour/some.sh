#!/bin/bash
# some.sh OUT FILM secs [FILM secs ...]: gathers single frames after a build
S=/tmp/claude-0/s/948675706019/scratchpad; cmake -S . -B build -G Ninja >/dev/null 2>&1; cmake --build build -j 32 2>&1 | grep -E 'error|FAILED' | cut -c1-250 | head -5; O=$S/colour/g/$1; shift; mkdir -p $O; while [ -n "$1" ]; do python3 $S/colour/cg.py $1 $O $2 2>&1 | grep -v WARN | tail -5; shift 2; done; ls $O | wc -l
