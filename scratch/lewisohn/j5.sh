cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-ab6b09d27a6f66bde
. /tmp/claude-0/s/948675706019/scratchpad/env.sh; export POSES=$PWD/poses_mine.json; L=/tmp/claude-0/s/948675706019/scratchpad/lewisohn
F=3 W=960 H=540 T=3 $L/go.sh f < $L/l6.txt
OLDLEW=1 python3 tools/video_match.py rank $L/rk2 2226 2244 204 188
python3 tools/video_match.py rank $L/rk3 2226 2244 204 188 2264
