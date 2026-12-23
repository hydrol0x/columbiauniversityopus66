#!/bin/bash
S=/tmp/claude-0/s/948675706019/scratchpad; . $S/env.sh; cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-a2d57a06d48bf86c0
$S/slot blender -b --python tools/blender/alma.py -- assets/models 2>&1 | grep "MODEL\|Error\|line \|INFO"
$S/slot ninja -C build 2>&1 | tail -2
$S/st/ral.sh
