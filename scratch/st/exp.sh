#!/bin/bash
# exp.sh NAME...: export models
S=/tmp/claude-0/s/948675706019/scratchpad; . $S/env.sh; cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-a2d57a06d48bf86c0
LIONH=${LIONH:-.0056} $S/slot blender -b --python tools/blender/b_statues.py -- assets/models "$@" 2>&1 | grep "MODEL\|Error\|line "; date
