#!/bin/bash
# tw.sh PX SPP names... : render twigs into $S/shrubs/tw
S=/tmp/claude-0/s/948675706019/scratchpad; cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-a0fdb3174ee1dd13a
blender -b -P tools/blender/shrubs.py -- $S/shrubs/tw "$@" 2>&1 | grep -E "^twig|Error|error|line " | head -40
