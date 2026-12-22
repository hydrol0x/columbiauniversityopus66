#!/bin/bash
S=/tmp/claude-0/s/948675706019/scratchpad; cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-a8e033d8e82f5a256; . $S/env.sh; $S/slot python3 $S/teachers/c/cmp.py $S/teachers/c/o "$@" 2>&1 | tail -${TAILN:-12}
