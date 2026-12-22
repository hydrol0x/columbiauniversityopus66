# exports every model named in todo.txt (whichever job gets the slot first does all of them)
cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-ad4dcfa6aab18a94c; export STREET_PREVIEW=/tmp/claude-0/s/948675706019/scratchpad/posts/prev; T=/tmp/claude-0/s/948675706019/scratchpad/posts/todo.txt; N="$(cat $T)"; : > $T
[ -n "$N" ] && timeout 400 blender -b --python tools/blender/b_posts.py -- assets/models $N 2>&1 | tee /tmp/claude-0/s/948675706019/scratchpad/posts/bnall.log
