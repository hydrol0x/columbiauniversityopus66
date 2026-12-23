cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-ab6b09d27a6f66bde
. /tmp/claude-0/s/948675706019/scratchpad/env.sh; export POSES=$PWD/poses_mine.json; L=/tmp/claude-0/s/948675706019/scratchpad/lewisohn
blender -b --python tools/blender/b_lewisohn.py -- assets/models lw_fence 2>&1 | grep -E "MODEL|Error"
python3 tools/cook_world.py /tmp/claude-0/s/948675706019/scratchpad/raw assets/world > $L/cook.log 2>&1; tail -1 $L/cook.log
OLDLEW=1 python3 tools/video_match.py rank $L/rk0 2310 2312 2344 2264
python3 tools/video_match.py rank $L/rk1 2310 2312 2344 2264
F=3 W=960 H=540 T=12 $L/go.sh e < $L/l4.txt
OLDLEW=1 F=2 W=960 H=540 T=3 $L/go.sh old < $L/l5.txt
