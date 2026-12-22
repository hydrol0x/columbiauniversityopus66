#!/bin/bash
cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-addf053dde87434a2; . /tmp/claude-0/s/948675706019/scratchpad/env.sh; P=/tmp/claude-0/s/948675706019/scratchpad/pulitzer
timeout 230 blender -b -P tools/blender/statues.py -- assets/models jefferson --shot $P/js > $P/bl3.log 2>&1; echo done >> $P/bl3.log
