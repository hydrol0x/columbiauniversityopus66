#!/bin/bash
# exp3.sh NAME... : models of b_statues.py in one queue entry ("alma" = alma.py)
S=/tmp/claude-0/s/948675706019/scratchpad; . $S/env.sh; cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-a2d57a06d48bf86c0; B=()
for n in "$@"; do [ $n = blender ] && continue; [ $n = alma ] && A=1 || B+=($n); done
[ ${#B[@]} -gt 0 ] && LIONH=${LIONH:-.0056} blender -b --python tools/blender/b_statues.py -- assets/models "${B[@]}" 2>&1 | grep "MODEL\|Error\|line "; date
[ -n "$A" ] && blender -b --python tools/blender/alma.py -- assets/models 2>&1 | grep "MODEL\|Error\|line "; date
