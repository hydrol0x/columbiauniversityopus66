#!/bin/bash
S=/tmp/claude-0/s/948675706019/scratchpad
for k in $(seq 40); do [ -f $S/revson/built2 ] && break; sleep 5; done
$S/revson/fin.sh "$@"
