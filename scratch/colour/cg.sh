#!/bin/bash
# cg.sh NAME FILM STEP [FILM STEP ...]  gathers frames of films into $S/colour/g/NAME, three runs side by side
S=/tmp/claude-0/s/948675706019/scratchpad; O=$S/colour/g/$1; shift; rm -rf $O; mkdir -p $O; python3 -c "import sys; sys.path.insert(0,'$S/colour'); import cg; cg.footprints()"
while [ -n "$1" ]; do L=($(python3 $S/colour/sel.py $1 $2 4)); for k in 0 1 2 3; do (sleep $((k*2)); python3 $S/colour/cg.py $1 $O ${L[$k]} 2>&1 | tail -3) & done; wait; echo "$1 done $(ls $O | wc -l)"; shift 2; done
