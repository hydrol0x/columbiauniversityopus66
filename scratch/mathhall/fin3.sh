#!/bin/bash
. /tmp/claude-0/s/948675706019/scratchpad/env.sh; D=/tmp/claude-0/s/948675706019/scratchpad/mathhall
if [ -z "$SLOT_HELD" ]; then exec /tmp/claude-0/s/948675706019/scratchpad/slot $D/fin3.sh "$@"; fi
FR=5 timeout 900 python3 $D/cmpall.py g e03 xdoor xatt xarch xwd xn v2344 v2309 v412
