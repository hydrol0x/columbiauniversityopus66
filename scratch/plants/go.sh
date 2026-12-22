#!/bin/bash
# go.sh TAG VIEW...: build and render
S=/tmp/claude-0/s/948675706019/scratchpad; . $S/env.sh; cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-a2c7b5ea3477d2b4e
timeout 500 $S/slot ninja -C build 2>&1 | grep -E "error|FAILED|warning" | head; t=$1; shift; timeout 500 $S/slot python3 $S/plants/rr.py $t "$@" 2>&1 | tail -5
