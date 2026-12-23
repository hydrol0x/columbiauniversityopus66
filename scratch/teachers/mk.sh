#!/bin/bash
S=/tmp/claude-0/s/948675706019/scratchpad; cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-a8e033d8e82f5a256; . $S/env.sh; [ "$1" = c ] && $S/slot cmake -S . -B build 2>&1 | tail -1; $S/slot ninja -C build 2>&1 | grep -E "error|FAILED|Linking|no work" | head -30
