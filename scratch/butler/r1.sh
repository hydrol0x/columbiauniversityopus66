cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-ad09eb5e50d2a1910; . /tmp/claude-0/s/948675706019/scratchpad/env.sh
blender -b --python tools/blender/b_butler.py -- assets/models butler_grille "butler_n_*" 2>&1 | grep "MODEL\|rror" | cut -c1-120
python3 /tmp/claude-0/s/948675706019/scratchpad/butler/cmp.py p1 152 154 1748:dusk 1760:dusk
