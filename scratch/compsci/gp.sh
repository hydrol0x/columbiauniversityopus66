#!/bin/bash
# prints the columns of the gap finder at x,y0,y1 of $1; morningside
S=/tmp/claude-0/s/948675706019/scratchpad; for a in $1; do echo "== $a"; GAPAT=$a ./build/morningside --gaps 2>/dev/null | grep '^y '; done
