cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-ad4dcfa6aab18a94c; P=/tmp/claude-0/s/948675706019/scratchpad/posts
unset STREET_PREVIEW; timeout 200 blender -b --python tools/blender/b_posts.py -- assets/models campus_lamp plaza_lamp campus_lamp_bronze avenue_pole avenue_pole_b crossing_sign > $P/bnall.log 2>&1; touch $P/models_done
export STREET_PREVIEW=$P/prev; mkdir -p $P/mtmp; timeout 200 blender -b --python tools/blender/b_posts.py -- $P/mtmp avenue_pole avenue_pole_b crossing_sign campus_lamp plaza_lamp >> $P/bnall.log 2>&1
