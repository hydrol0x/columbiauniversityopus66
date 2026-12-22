#!/bin/bash
# go.sh LOG args... : rend.py through the shared queue
cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-ab65d546a586b0b83; . /tmp/claude-0/s/948675706019/scratchpad/env.sh; export POSES=$PWD/poses_mine.json; L=$1; shift
exec /tmp/claude-0/s/948675706019/scratchpad/slot timeout 420 python3 /tmp/claude-0/s/948675706019/scratchpad/hartley/rend.py "$@" > /tmp/claude-0/s/948675706019/scratchpad/hartley/$L 2>&1
