#!/bin/bash
# go.sh OUTDIR VIEW...: build, render, and stop loudly when either fails
. /tmp/claude-0/s/948675706019/scratchpad/plaza_env.sh; D=$1; shift
o=$($SLOT ninja -C build 2>&1); c=$?; if [ $c != 0 ]; then echo "BUILD FAILED rc $c"; echo "$o" | grep -E "error:|Error|No space" | head -12; exit 1; fi
T=$(date +%s); for k in 1 2 3; do o=$($SLOT python3 $O/shots.py $O/$D "$@" 2>&1); c=$?; [ $c = 0 ] && break; echo "render rc $c: $(echo "$o" | tail -1)"; sleep 45; done
echo "$o" | grep -iE "error|warn" | head -5
for v in "$@"; do f=$O/$D/${v/:/_}.jpg; [ -f $f ] && [ $(stat -c %Y $f) -ge $((T-90)) ] || echo "STALE OR MISSING $f"; done; echo ok
