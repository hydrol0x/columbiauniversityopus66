#!/bin/bash
# round.sh TAG "models" views...   (one slot for the export and the renders)
. /tmp/claude-0/s/948675706019/scratchpad/env.sh; D=/tmp/claude-0/s/948675706019/scratchpad/mathhall
if [ -z "$SLOT_HELD" ]; then exec /tmp/claude-0/s/948675706019/scratchpad/slot $D/round.sh "$@"; fi
T=$1; M=$2; shift 2; [ -n "$M" ] && $D/export.sh $M
exec timeout 900 python3 $D/cmpall.py $T "$@"
