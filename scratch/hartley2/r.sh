#!/bin/bash
# r.sh BIN POSES OUTPREFIX SEC... : full renders beside the film
H=/tmp/claude-0/s/948675706019/scratchpad/hartley2; cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-a9896617d2dd455f8; export SLOT=/tmp/claude-0/s/948675706019/scratchpad/slot
export POSES=$H/$2; . /tmp/claude-0/s/948675706019/scratchpad/env.sh; export ENG=$H/$1 NOBAKE=1; O=$3; shift 3; $SLOT python3 $H/rendx.py 512 6 $H/$O "$@"
