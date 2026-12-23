#!/bin/bash
S=/tmp/claude-0/s/948675706019/scratchpad; cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-ae0b6a7369368ad07; . $S/env.sh; $SLOT ninja -C build 2>&1 | grep -E "error|FAILED|warning: unused" | head; echo built
