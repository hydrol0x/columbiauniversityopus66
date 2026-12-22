cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-a3012a63aedbac5f7; S=/tmp/claude-0/s/948675706019/scratchpad; date
[ -n "$LETTERS" ] && blender -b --python tools/blender/b_dodge.py -- assets/models 2>&1 | grep -i "error\|Traceback"
[ -n "$COOK" ] && { python3 tools/cook_world.py $S/raw assets/world 2>&1 | tail -1; echo "cook ${PIPESTATUS[0]}"; }
date; cd $S/dodge; python3 rn.py "$@"; echo done; date
