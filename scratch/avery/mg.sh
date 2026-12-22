#!/bin/bash
cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-ad8134e1d2de447a1; O=/tmp/claude-0/s/948675706019/scratchpad/avery
cmake -S . -B build -G Ninja >/dev/null 2>&1; timeout 570 ninja -C build 2>&1 | grep -E "error|FAILED|Linking"
