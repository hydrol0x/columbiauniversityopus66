#!/bin/bash
cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-addf053dde87434a2; . /tmp/claude-0/s/948675706019/scratchpad/env.sh
S=/tmp/claude-0/s/948675706019/scratchpad/slot; P=/tmp/claude-0/s/948675706019/scratchpad/pulitzer
$S blender -b --python tools/blender/b_pulitzer.py -- assets/models pz_shield pz_col_s --shot $P 2>&1 | tail -8
$S blender -b --python tools/blender/statues.py -- assets/models jefferson --shot $P 2>&1 | tail -5
ls -la assets/models/pz_shield.mdl assets/models/pz_col_s.mdl assets/models/jefferson.mdl
