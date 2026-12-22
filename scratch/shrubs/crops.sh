#!/bin/bash
# crops.sh OUTDIR "name view u v w" ...  film | ours at 4K (uses video_match, morningside: runs on the graphics machine)
S=/tmp/claude-0/s/948675706019/scratchpad; O=$S/shrubs/$1; shift; mkdir -p $O
for a in "$@"; do set -- $a; python3 $S/film.py crop $O/$1.jpg tour:$2 $3 $4 $5 $6 2>&1 | grep -iv "^$" | tail -1 | cut -c1-120; done
