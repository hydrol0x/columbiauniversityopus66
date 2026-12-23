#!/bin/bash
# go.sh OUT.jpg CMD...: remove the old picture, run, say how it ended
cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-ae0b6a7369368ad07; S=/tmp/claude-0/s/948675706019/scratchpad; . $S/env.sh; export POSES=$PWD/poses_mine.json; o=$1; shift; rm -f $o; "$@" </dev/null; ls -la $o; date -u
