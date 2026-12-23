#!/bin/bash
. /tmp/claude-0/s/948675706019/scratchpad/env.sh; D=/tmp/claude-0/s/948675706019/scratchpad/mathhall
if [ -z "$SLOT_HELD" ]; then exec /tmp/claude-0/s/948675706019/scratchpad/slot $D/fin4.sh "$@"; fi
FR=5 timeout 600 python3 $D/cmpall.py m w07 v2344
