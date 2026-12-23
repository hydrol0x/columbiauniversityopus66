#!/bin/bash
cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-a2d68a25ee73d9825
/tmp/claude-0/s/948675706019/scratchpad/slot timeout 900 blender -b --python tools/blender/b_mathematics.py -- assets/models "$@" --shot /tmp/claude-0/s/948675706019/scratchpad/mathhall/bl 2>&1 | grep -E "tris|Error|error|line|Trace"
