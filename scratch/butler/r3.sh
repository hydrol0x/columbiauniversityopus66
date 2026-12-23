cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-ad09eb5e50d2a1910; export POSES=$PWD/poses_mine.json; . /tmp/claude-0/s/948675706019/scratchpad/env.sh
blender -b --python tools/blender/b_butler.py -- assets/models butler_swag butler_lantern butler_door butler_worn 2>&1 | grep "MODEL\|rror" | cut -c1-120
python3 tools/video_match.py solve /tmp/claude-0/s/948675706019/scratchpad/butler/s3.jpg "1732 21 -206 174 5" "1764 1.96 -204.66 -119.8 10" 2>&1 | tail -6
python3 /tmp/claude-0/s/948675706019/scratchpad/butler/cmp.py p3 1732:dusk 1764:dusk 1748:dusk 1588:dusk a1604="dusk 51.3 -225.8 41.9 180 5 55.5" 154
