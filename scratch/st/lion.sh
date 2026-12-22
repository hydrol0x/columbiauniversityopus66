#!/bin/bash
S=/tmp/claude-0/s/948675706019/scratchpad; . $S/env.sh; cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-a2d57a06d48bf86c0
date; $S/slot blender -b --python tools/blender/b_statues.py -- assets/models scholars_lion 2>&1 | grep "MODEL\|Error\|line \|INFO"; date
cd $S/st; python3 rs.py li 1280 720 432 434 436 446 448 440 "h138=-45.3,65.2,47.6,-128,11,42@$S/refvid/alumni/f_0138.jpg" "h140=-44.2,61.35,47.5,180,17,34@$S/refvid/alumni/f_0140.jpg" | tail -3
