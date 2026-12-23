#!/bin/bash
cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-aab7b486a5c4a4244; G=/tmp/claude-0/s/948675706019/scratchpad/groundmat
export PLANTS=$G/plants
exec /tmp/claude-0/s/948675706019/scratchpad/slot python3 tools/cook_ground.py $G/src ${OUT:-assets/textures} "$@"
