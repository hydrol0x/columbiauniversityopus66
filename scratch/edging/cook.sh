#!/bin/bash
S=/tmp/claude-0/s/948675706019/scratchpad; cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-af87b543d1ea4b22e
$S/slot python3 tools/cook_world.py $S/raw assets/world > $S/edging/cook.log 2>&1 || { echo COOK FAILED; tail -3 $S/edging/cook.log; exit 1; }
