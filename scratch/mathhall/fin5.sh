#!/bin/bash
. /tmp/claude-0/s/948675706019/scratchpad/env.sh; D=/tmp/claude-0/s/948675706019/scratchpad/mathhall
if [ -z "$SLOT_HELD" ]; then exec /tmp/claude-0/s/948675706019/scratchpad/slot $D/fin5.sh "$@"; fi
cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-a2d68a25ee73d9825
timeout 600 blender -b --python tools/blender/b_mathematics.py -- assets/models h96_crestF h96_crestB h96_crestC h96_acro --shot $D/bl 2>&1 | grep -E "tris|Error|error|line|Trace"
FR=5 timeout 900 python3 $D/cmpall.py q w07 e03 xatt v2344 v2309 v412
