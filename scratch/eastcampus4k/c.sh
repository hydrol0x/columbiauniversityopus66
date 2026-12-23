#!/bin/bash
# c.sh OUT film:sec U V W H
S=/tmp/claude-0/s/948675706019/scratchpad; export SLOT=$S/slot; . $S/env.sh; cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-afae4eb49470e1fd7; export POSES=$PWD/poses_mine.json
$SLOT python3 $S/film.py crop "$@" 2>&1 | grep -iE "error|no proto|Trace" | head -5
