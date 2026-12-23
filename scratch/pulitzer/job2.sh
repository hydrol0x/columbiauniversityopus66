#!/bin/bash
cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-addf053dde87434a2; . /tmp/claude-0/s/948675706019/scratchpad/env.sh; export POSES=$PWD/poses_mine.json; P=/tmp/claude-0/s/948675706019/scratchpad/pulitzer
timeout 100 blender -b -P tools/blender/b_pulitzer.py -- assets/models pz_shield pz_lantern pz_bracket > $P/bl2.log 2>&1
timeout 200 python3 tools/cook_world.py /tmp/claude-0/s/948675706019/scratchpad/raw assets/world > $P/cook.log 2>&1
timeout 300 python3 $P/rend.py b 40 1800 1886 1904 1920 1922 1924 2156 4 air_se > $P/rend.log 2>&1
echo done >> $P/rend.log
