cd /home/user/columbiauniversityopus66/.claude/worktrees/agent-ab6b09d27a6f66bde
. /tmp/claude-0/s/948675706019/scratchpad/env.sh; export POSES=$PWD/poses_mine.json; L=/tmp/claude-0/s/948675706019/scratchpad/lewisohn
export OLDLEW=1
F=8 W=960 H=540 T=3 $L/go.sh old < $L/l9.txt
python3 tools/video_match.py rank $L/rk5 2310 2312 2344 2264 2226 2244
