#!/bin/bash
cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-a2d57a06d48bf86c0; S=/tmp/claude-0/s/948675706019/scratchpad; . $S/env.sh
date; blender -b --python tools/blender/b_statues.py -- assets/models 2>&1 | grep "MODEL\|Error\|line "; date; blender -b --python tools/blender/alma.py -- assets/models 2>&1 | grep "MODEL\|Error\|line " 
python3 tools/cook_world.py $S/raw assets/world 2>&1 | tail -1; date
W=/home/user/columbiauniversityopus66/.claude/worktrees/agent-a2d57a06d48bf86c0; if [ -s nj.log ] && grep -q "Linking CXX executable" nj.log && [ $W/build/morningside -nt $W/src/b_low.cpp ]; then ./jobF.sh; else echo "binary not ready, shots left out"; fi
date
