#!/bin/bash
cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-a2d57a06d48bf86c0; S=/tmp/claude-0/s/948675706019/scratchpad; . $S/env.sh
blender -b --python tools/blender/b_statues.py -- assets/models $1 2>&1 | grep "MODEL\|Error\|line\|error" 
[ -n "$2" ] && python3 tools/cook_world.py $S/raw assets/world 2>&1 | tail -1
cd $S/statues; shift 2; timeout 300 python3 shots.py out.jpg "$@" 2>&1 | tail -3
[ -f runfm ] && timeout 200 ven/bin/python fmsim.py 2>&1 | grep -v "^\[W\|^W2" | tail -14
rm -f runfm
