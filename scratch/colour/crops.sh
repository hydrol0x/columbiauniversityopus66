#!/bin/bash
# crops.sh OUTDIR LIST: lines  name view u v w [h]
S=/tmp/claude-0/s/948675706019/scratchpad; mkdir -p $1; while read n v u q w h; do [ -n "$n" ] && python3 $S/film.py crop $1/$n.jpg $v $u $q $w $h 2>&1 | grep -v Warn; done < $2
