cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-ad4dcfa6aab18a94c; export STREET_PREVIEW=/tmp/claude-0/s/948675706019/scratchpad/posts/prev
timeout 200 blender -b --python tools/blender/street_nyc.py -- assets/models hydrant
timeout 230 blender -b --python tools/blender/b_posts.py -- assets/models campus_lamp_b campus_lamp_c plaza_lamp campus_lamp_bronze chain_bollard door_post pole_banner
