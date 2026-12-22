#!/bin/bash
# cr.sh LIST OUT FRAMES: cook the ground, then render
D=/tmp/claude-0/s/948675706019/scratchpad/furnald; cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-a062b9b3c045035b3; . /tmp/claude-0/s/948675706019/scratchpad/env.sh
python3 tools/cook_world.py /tmp/claude-0/s/948675706019/scratchpad/raw assets/world > $D/cook.log 2>&1; echo real >> $D/cook.log; $D/render.sh "$@"
