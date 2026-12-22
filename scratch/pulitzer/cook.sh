#!/bin/bash
cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-addf053dde87434a2; . /tmp/claude-0/s/948675706019/scratchpad/env.sh
timeout 230 python3 tools/cook_world.py /tmp/claude-0/s/948675706019/scratchpad/raw assets/world 2>&1 | tail -5; git status --short | grep -v "^M \|^A " | head
