#!/bin/bash
# fin.sh OUT view...: build, then pairs film | ours, small, and the numbers of the same frames (tour)
S=/tmp/claude-0/s/948675706019/scratchpad; O=$S/colour/$1; shift; mkdir -p $O; cmake -S . -B build -G Ninja >/dev/null 2>&1; cmake --build build -j 32 2>&1 | grep -E 'error|FAILED' | cut -c1-250 | head -5
python3 $S/film.py pair $O "$@" 2>&1 | grep -v WARN | tail -5; ls $O | wc -l
