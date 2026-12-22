#!/bin/bash
cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-ab65d546a586b0b83; S=/tmp/claude-0/s/948675706019/scratchpad/hartley
timeout 150 python3 tools/cook_world.py /tmp/claude-0/s/948675706019/scratchpad/raw assets/world > $S/cook.log 2>&1; echo "cook $?"; ninja -C build 2>&1 | grep "error\|FAILED\|Linking"
