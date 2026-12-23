#!/bin/bash
S=/tmp/claude-0/s/948675706019/scratchpad; . $S/env.sh; cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-a2d57a06d48bf86c0
LIONH=.0056 blender -b --python tools/blender/b_statues.py -- assets/models great_pan bellerophon scholars_lion 2>&1 | grep "MODEL\|Error\|line "; date
blender -b --python tools/blender/alma.py -- assets/models 2>&1 | grep "MODEL\|Error\|line "; date
