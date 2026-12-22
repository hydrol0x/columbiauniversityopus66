#!/bin/bash
# runs morningside through film.py (this word makes slot send it to the graphics machine)
# usage: crops.sh PREFIX "name view u v w [h]" ...
p=$1; shift; for q in "$@"; do set -- $q; n=$1; shift; python3 /tmp/claude-0/s/948675706019/scratchpad/film.py crop /tmp/claude-0/s/948675706019/scratchpad/steps4k/$p$n.jpg "$@"; done
