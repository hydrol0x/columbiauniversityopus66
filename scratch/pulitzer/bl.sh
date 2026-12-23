#!/bin/bash
cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-addf053dde87434a2; . /tmp/claude-0/s/948675706019/scratchpad/env.sh
/tmp/claude-0/s/948675706019/scratchpad/slot blender -b --python tools/blender/b_pulitzer.py -- assets/models ${1:-pz_shield pz_col_s} --shot /tmp/claude-0/s/948675706019/scratchpad/pulitzer 2>&1 | tail -15
