#!/bin/bash
# crops.sh OUTDIR "SEC U V W" ...   film | ours at 4K (film.py drives video_match and morningside: goes to the graphics machine)
S=/tmp/claude-0/s/948675706019/scratchpad; O=$1; shift; mkdir -p $O; for a in "$@"; do set -- $a; python3 $S/film.py crop $O/$1_$2.jpg tour:$1 $2 $3 $4; done
