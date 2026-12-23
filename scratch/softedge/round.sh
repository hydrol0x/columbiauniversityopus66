#!/bin/bash
# round.sh NAME VIEW...: 4K renders of our views into softedge/NAME, from the work tree
S=/tmp/claude-0/s/948675706019/scratchpad; . $S/env.sh; n=$1; shift; $S/slot python3 $S/softedge/cap.py $S/softedge/$n "$@" 2>&1 | grep -v "^tour\|^kid\|^oct" | tail -15
