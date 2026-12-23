#!/bin/bash
# crops.sh OUTPREFIX "name view u v w" ... : film | ours   (film.py)
S=/tmp/claude-0/s/948675706019/scratchpad; P=$1; shift
for v in "$@"; do set -- $v; timeout 200 python3 $S/film.py crop $S/blocks/k/$P$1.jpg $2 $3 $4 $5 2>&1 | grep -v onnx | tail -1; done
