#!/bin/bash
# cmp.sh OUTDIR VIEW...   pairs film over ours, no baked light
S=/tmp/claude-0/s/948675706019/scratchpad; . $S/env.sh; export POSES=$PWD/poses_mine.json; $S/slot python3 $S/film.py pair "$@"
