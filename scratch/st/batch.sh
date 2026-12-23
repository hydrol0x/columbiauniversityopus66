S=/tmp/claude-0/s/948675706019/scratchpad; . $S/env.sh; cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-a2d57a06d48bf86c0
LIONH=.0056 blender -b --python $S/st/lionc.py -- assets/models scholars_lion --new 2>&1 | grep -A3 "MODEL\|Error\|line \|INFO hair"; date
for m in "$@"; do blender -b -P tools/blender/b_statues.py -- assets/models $m 2>&1 | grep -A3 "MODEL\|Error\|line "; date; done
