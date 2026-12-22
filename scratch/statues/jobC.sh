#!/bin/bash
cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-a2d57a06d48bf86c0; S=/tmp/claude-0/s/948675706019/scratchpad; . $S/env.sh
date; blender -b --python tools/blender/b_statues.py -- assets/models three_way_points 2>&1 | grep "MODEL\|Error"; blender -b --python tools/blender/alma.py -- assets/models 2>&1 | grep "MODEL\|Error\|line\|error" 
python3 tools/cook_world.py $S/raw assets/world 2>&1 | tail -1
cd $S/statues; timeout 400 python3 shots.py out.jpg 372 374 380 382 426 430 434 436 440 446 256 684 976 1052 1148 1192 lionface=-46.2,62.4,48.0,-138.7,18,45 lionN=-48.7,66.0,47.9,-90,3,42 moore=-69.1,51,47.8,90,-3,35 martel=37.8,150.5,48.2,20.3,5,28 alma=-.5,-61.5,47.0,90,12,36 almaface=-.5,-58.3,48.3,90,14,24 lionE=-44.5,61.4,47.9,180,8,40 court=-45,55,48.2,120,-8,60 2>&1 | tail -3
date
