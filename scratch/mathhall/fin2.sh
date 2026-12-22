#!/bin/bash
. /tmp/claude-0/s/948675706019/scratchpad/env.sh; D=/tmp/claude-0/s/948675706019/scratchpad/mathhall
if [ -z "$SLOT_HELD" ]; then exec /tmp/claude-0/s/948675706019/scratchpad/slot $D/fin2.sh "$@"; fi
FR=5 OLDROOT=$D/base timeout 600 python3 $D/cmpall.py base w07 e03 v2344 v2309 v412 v2260
FR=5 timeout 600 python3 $D/cmpall.py f xdn xdoor v2344 v2309 v412 v2260
