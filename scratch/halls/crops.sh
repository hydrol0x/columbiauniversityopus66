#!/bin/bash
# crops.sh DIR name:VIEW:U:V:W ... : several film|ours crops in one trip
S=/tmp/claude-0/s/948675706019/scratchpad; D=$1; shift; mkdir -p $D
for a in "$@"; do IFS=: read n f s u v w h <<< "$a"; python3 $S/film.py crop $D/$n.jpg $f:$s $u $v $w $h 2>&1 | tail -1; done
