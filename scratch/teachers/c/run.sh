#!/bin/bash
# run.sh name:sec[:x,y,w,h] ... (morningside, needs slot)
S=/tmp/claude-0/s/948675706019/scratchpad; cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-a8e033d8e82f5a256; exec python3 $S/teachers/c/cmp.py $S/teachers/c/o "$@"
